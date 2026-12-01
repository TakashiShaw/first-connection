"""HTTP layer: validate the form, choose a data source, return ranked profiles."""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import BadRequest, UnsupportedMediaType

from services.matching import CAREERS, LOCATIONS, build_query, rank_profiles, validate_filters
from services import search

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        OPENAI_API_KEY=os.environ.get("OPENAI_API_KEY", "").strip(),
        OPENAI_MODEL=os.environ.get("OPENAI_MODEL", "gpt-5-mini"),
        MAX_CONTENT_LENGTH=4096,
    )
    if test_config:
        app.config.update(test_config)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/config")
    def configuration():
        return jsonify({
            "live_ready": bool(app.config["OPENAI_API_KEY"]),
            "careers": [{"value": key, "label": value["label"]} for key, value in CAREERS.items()],
            "locations": [{"value": key, "label": value} for key, value in LOCATIONS.items()],
        })

    @app.post("/api/discover")
    def discover():
        try:
            career, location, mode = validate_filters(request.get_json())
        except (ValueError, BadRequest, UnsupportedMediaType) as error:
            message = str(error) if isinstance(error, ValueError) else "Send a valid JSON search request."
            return jsonify({"error": message}), 400
        query = build_query(career, location)
        try:
            if mode == "demo":
                results = json.loads((ROOT / "data" / "demo_profiles.json").read_text())
            else:
                results = search.search_public_profiles(query, app.config["OPENAI_API_KEY"], app.config["OPENAI_MODEL"])
        except search.SearchError as error:
            return jsonify({"error": str(error)}), error.status
        return jsonify({
            "mode": mode,
            "query": query if mode == "live" else None,
            "profiles": rank_profiles(results, career, location, demo=mode == "demo"),
            "notice": "Fictional examples for exploring the workflow." if mode == "demo" else "AI-assisted search summaries are unverified. Check each linked source before outreach.",
        })

    @app.errorhandler(413)
    def oversized_request(_error):
        return jsonify({"error": "The search request is too large."}), 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002, debug=False)
