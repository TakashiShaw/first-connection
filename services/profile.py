"""Professional background stored locally, separate from the public source code."""

import json
import os
from pathlib import Path
import tempfile

from services.matching import normalize_keyword

EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "data" / "profile.example.json"
TEXT_FIELDS = ("display_name", "school", "education", "experience", "activities", "projects", "skills")


def validate_profile(data):
    if not isinstance(data, dict):
        raise ValueError("Send a professional profile with text fields and suggested keywords.")
    profile = {}
    for field in TEXT_FIELDS:
        value = data.get(field, "")
        limit = 120 if field in ("display_name", "school") else 3000
        if not isinstance(value, str) or len(value) > limit or "\x00" in value:
            raise ValueError(f"Check the {field.replace('_', ' ')} field (maximum {limit} characters).")
        profile[field] = value.strip()
    if not profile["display_name"]:
        raise ValueError("Give your profile a display name.")
    profile["school"] = normalize_keyword(profile["school"])
    keywords = data.get("keywords", [])
    if not isinstance(keywords, list) or len(keywords) > 16:
        raise ValueError("Use up to 16 suggested keywords.")
    normalized = [normalize_keyword(value) for value in keywords]
    profile["keywords"] = list(dict.fromkeys(value for value in normalized if value))
    return profile


def load_profile(path):
    path = Path(path)
    configured = path.is_file()
    try:
        source = path if configured else EXAMPLE_PATH
        return validate_profile(json.loads(source.read_text())), configured
    except (OSError, ValueError) as error:
        # Never overwrite an unreadable personal profile with an empty example.
        raise ValueError("Your local profile could not be read. Check instance/profile.json before saving changes.") from error


def save_profile(path, data):
    profile = validate_profile(data)
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as handle:
            temporary = handle.name
            json.dump(profile, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)
    return profile
