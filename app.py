"""HTTP layer: validate the form, choose a data source, return ranked profiles."""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import BadRequest, UnsupportedMediaType

from services.matching import CAREERS, LOCATIONS, build_query, normalize_keyword, rank_profiles, validate_filters
from services import search
from services.profile import load_profile, save_profile
from services import contacts
from services.hosting import configure_hosting, data_paths, is_owner, reserve_live_search, storage_label

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


def create_app(test_config=None):
    app = Flask(__name__)
    hosted = os.environ.get("DEPLOYMENT_MODE") == "hosted"
    directory = Path(os.environ.get("APP_DATA_DIR", ROOT / "instance"))
    app.config.update(
        OPENAI_API_KEY=os.environ.get("OPENAI_API_KEY", "").strip(),
        OPENAI_MODEL=os.environ.get("OPENAI_MODEL", "gpt-5-mini"),
        MAX_CONTENT_LENGTH=24576,
        PROFILE_PATH=directory / "profile.json",
        CONTACTS_PATH=directory / "contacts.sqlite3",
        DATA_DIR=directory,
        HOSTED=hosted,
        STORAGE_PERSISTENT=os.environ.get("STORAGE_PERSISTENT", "true").lower() == "true",
        SECRET_KEY=os.environ.get("APP_SECRET_KEY"),
        WORKSPACE_PASSWORD_HASH=os.environ.get("WORKSPACE_PASSWORD_HASH", ""),
        SESSION_COOKIE_SECURE=hosted,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        LIVE_SEARCH_DAILY_LIMIT=20,
    )
    if test_config:
        app.config.update(test_config)
    if not test_config or "SESSION_COOKIE_SECURE" not in test_config:
        app.config["SESSION_COOKIE_SECURE"] = app.config["HOSTED"]
    configure_hosting(app)
    initial_profile = os.environ.get("BOOTSTRAP_PROFILE_JSON") if app.config["HOSTED"] else None
    if initial_profile and not Path(app.config["PROFILE_PATH"]).exists():
        # The private environment seed is never included in public source or API calls.
        save_profile(app.config["PROFILE_PATH"], json.loads(initial_profile))

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/config")
    def configuration():
        return jsonify({
            "live_ready": bool(app.config["OPENAI_API_KEY"]) and is_owner(),
            "hosted": app.config["HOSTED"],
            "workspace_owner": is_owner(),
            "careers": [{"value": key, "label": value["label"]} for key, value in CAREERS.items()],
            "locations": [{"value": key, "label": value} for key, value in LOCATIONS.items()],
        })

    @app.post("/api/discover")
    def discover():
        try:
            payload = request.get_json()
            careers, location, mode = validate_filters(payload)
            keywords = normalize_keyword(payload.get("keywords", ""))
            use_profile = payload.get("use_profile", True)
            if not isinstance(use_profile, bool):
                raise ValueError("Choose whether to use your profile.")
            cmu_only = payload.get("cmu_only", False)
            if not isinstance(cmu_only, bool):
                raise ValueError("Choose whether to require CMU education.")
            profile, _configured = load_profile(data_paths()[0])
        except (ValueError, BadRequest, UnsupportedMediaType) as error:
            message = str(error) if isinstance(error, ValueError) else "Send a valid JSON search request."
            return jsonify({"error": message}), 400
        school = profile["school"] if use_profile else ""
        query = build_query(careers, location, keywords=keywords, cmu_only=cmu_only)
        try:
            if mode == "demo":
                results = json.loads((ROOT / "data" / "demo_profiles.json").read_text())
                generated_count = len(results)
            else:
                reserve_live_search()
                report = search.search_public_profiles(query, app.config["OPENAI_API_KEY"], app.config["OPENAI_MODEL"])
                results, generated_count = report["profiles"], report["generated_count"]
        except search.SearchError as error:
            return jsonify({"error": str(error)}), error.status
        profiles = rank_profiles(results, careers, location, demo=mode == "demo", keywords=keywords,
                                 background_keywords=profile["keywords"] if use_profile else (), school=school, cmu_only=cmu_only)
        empty_reason, empty_message = None, None
        if not profiles and mode == "live":
            if not generated_count:
                empty_reason = "no_suggestions"
                empty_message = "This search returned no profile suggestions this time. That does not mean no relevant people exist. Try the same search again or a related keyword."
            elif not results:
                empty_reason = "unconfirmed_sources"
                empty_message = "The search suggested profiles, but their links could not be confirmed against its sources. We left those results out. Try the search again."
            else:
                empty_reason = "no_matching_summaries"
                empty_message = ("Profiles with supported links came back, but their summaries did not establish all your selected filters, including CMU education."
                                 if cmu_only else "Profiles with supported links came back, but their summaries did not establish your selected career or keyword. Try a related keyword or another search.")
            if cmu_only:
                empty_message += " CMU education only is on. Turn it off to include people from other schools or with unconfirmed education."
        scope = f"{', '.join(CAREERS[area]['label'] for area in careers)} · {LOCATIONS[location]}"
        scope += " · CMU education only" if cmu_only else " · All schools"
        if keywords:
            scope += f" · Keyword: {keywords}"
        return jsonify({
            "mode": mode,
            "query": query if mode == "live" else None,
            "scope": scope,
            "cmu_only": cmu_only,
            "careers": careers,
            "profiles": profiles,
            "search_stats": {"suggested": generated_count, "source_supported": len(results), "displayed": len(profiles)} if mode == "live" else None,
            "empty_reason": empty_reason,
            "empty_message": empty_message,
            "notice": "Fictional examples for exploring the workflow." if mode == "demo" else "AI-assisted search summaries are unverified. Check each linked source before outreach.",
        })

    @app.get("/api/profile")
    def get_profile():
        try:
            profile, configured = load_profile(data_paths()[0])
            return jsonify({"profile": profile, "configured": configured, "storage_label": storage_label()})
        except ValueError as error:
            return jsonify({"error": str(error)}), 503

    @app.put("/api/profile")
    def update_profile():
        try:
            # Reject edits if the existing file is unreadable, preserving recovery.
            path = data_paths()[0]
            load_profile(path)
            profile = save_profile(path, request.get_json())
            return jsonify({"profile": profile, "configured": True, "storage_label": storage_label()})
        except (ValueError, BadRequest, UnsupportedMediaType) as error:
            message = str(error) if isinstance(error, ValueError) else "Send valid JSON profile fields."
            return jsonify({"error": message}), 400
        except OSError:
            return jsonify({"error": "Your profile could not be saved. Please try again."}), 503

    @app.errorhandler(413)
    def oversized_request(_error):
        return jsonify({"error": "The search request is too large."}), 413

    @app.get("/api/contacts")
    def saved_contacts():
        return jsonify({"contacts": [contacts.present(contact) for contact in contacts.list_contacts(data_paths()[1])],
                        "storage_label": storage_label(),
                        "statuses": [{"value": value, "label": label} for value, label in contacts.STATUSES.items()]})

    @app.post("/api/contacts")
    def add_contact():
        try:
            contact, created = contacts.save_contact(data_paths()[1], request.get_json())
            return jsonify({"contact": contacts.present(contact), "created": created}), 201 if created else 200
        except (ValueError, BadRequest, UnsupportedMediaType) as error:
            message = str(error) if isinstance(error, ValueError) else "Send a valid contact record."
            return jsonify({"error": message}), 400

    @app.patch("/api/contacts/<int:contact_id>")
    def edit_contact(contact_id):
        try:
            contact = contacts.update_contact(data_paths()[1], contact_id, request.get_json())
            if contact is None:
                return jsonify({"error": "That saved contact could not be found. Refresh your list."}), 404
            return jsonify({"contact": contacts.present(contact)})
        except (ValueError, BadRequest, UnsupportedMediaType) as error:
            message = str(error) if isinstance(error, ValueError) else "Send valid tracking fields."
            return jsonify({"error": message}), 400

    @app.errorhandler(contacts.ContactStoreError)
    def storage_error(error):
        return jsonify({"error": str(error)}), 503

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002, debug=False)
