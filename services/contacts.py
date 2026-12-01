"""A local SQLite contact book. Contact records never go to the search API."""

from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import sqlite3
from zoneinfo import ZoneInfo

from services.matching import canonical_profile_url

STATUSES = {
    "saved": "Saved",
    "contacted": "Contacted",
    "connected": "Connected",
    "replied": "Replied",
    "scheduled": "Chat scheduled",
    "met": "Met",
    "followed_up": "Followed up",
    "paused": "Paused",
}
SCHEMA = """
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY,
    url TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    reasons TEXT NOT NULL,
    mode TEXT NOT NULL CHECK (mode IN ('live', 'demo')),
    status TEXT NOT NULL DEFAULT 'saved',
    notes TEXT NOT NULL DEFAULT '',
    last_contacted_on TEXT,
    next_step_on TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)
"""


class ContactStoreError(Exception):
    pass


@contextmanager
def connection(path):
    database = None
    try:
        path = Path(path)
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        database = sqlite3.connect(path, timeout=3)
        database.row_factory = sqlite3.Row
        with database:
            database.execute(SCHEMA)
            yield database
    except (sqlite3.Error, OSError):
        # Never reset or replace a database that cannot be read.
        raise ContactStoreError("Contact storage is unavailable. Please try again; existing records have not been reset.") from None
    finally:
        if database is not None:
            database.close()


def text_field(value, name, limit, required=False):
    if not isinstance(value, str) or len(value) > limit or "\x00" in value:
        raise ValueError(f"Check {name}: use text of up to {limit} characters.")
    value = value.strip()
    if required and not value:
        raise ValueError(f"Add {name} before saving.")
    return value


def calendar_date(value):
    if value in (None, ""):
        return None
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError()
        return value
    except (TypeError, ValueError):
        raise ValueError("Use a valid calendar date in YYYY-MM-DD format.") from None


def decode(row):
    contact = dict(row)
    contact["reasons"] = json.loads(contact["reasons"])
    return contact


def save_contact(path, payload):
    if not isinstance(payload, dict):
        raise ValueError("Choose a search result to save.")
    mode = payload.get("mode")
    if mode not in ("live", "demo"):
        raise ValueError("Identify this as a live result or a practice example.")
    url = canonical_profile_url(payload.get("url"), demo=mode == "demo")
    if not url or (mode == "demo" and not url.startswith("https://example.com/people/")):
        raise ValueError("Save a supported profile link. Practice contacts must be fictional examples.")
    title = text_field(payload.get("title"), "a name or profile title", 300, required=True)
    summary = text_field(payload.get("summary", ""), "the search summary", 2000)
    reasons = payload.get("reasons", [])
    if not isinstance(reasons, list) or len(reasons) > 10:
        raise ValueError("Use up to ten match reasons.")
    reasons = [text_field(reason, "each match reason", 600) for reason in reasons]
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connection(path) as database:
        cursor = database.execute(
            "INSERT INTO contacts (url,title,summary,reasons,mode,created_at,updated_at) "
            "VALUES (?,?,?,?,?,?,?) ON CONFLICT(url) DO NOTHING",
            (url, title, summary, json.dumps(reasons), mode, now, now),
        )
        created = cursor.rowcount == 1
        contact = decode(database.execute("SELECT * FROM contacts WHERE url = ?", (url,)).fetchone())
    # Re-saving does not overwrite notes, dates, progress, or the original snapshot.
    return contact, created


def list_contacts(path):
    with connection(path) as database:
        return [decode(row) for row in database.execute("SELECT * FROM contacts ORDER BY updated_at DESC, id DESC")]


def update_contact(path, contact_id, payload):
    fields = {"status", "notes", "last_contacted_on", "next_step_on"}
    if not isinstance(payload, dict) or not payload or set(payload) - fields:
        raise ValueError("Update only status, notes, and contact dates.")
    with connection(path) as database:
        row = database.execute("SELECT * FROM contacts WHERE id = ?", (contact_id,)).fetchone()
        if row is None:
            return None
        contact = decode(row)
        contact.update(payload)
        status = contact["status"]
        if not isinstance(status, str) or status not in STATUSES:
            raise ValueError("Choose a listed outreach status.")
        notes = text_field(contact["notes"], "notes", 5000)
        last = calendar_date(contact["last_contacted_on"])
        next_on = calendar_date(contact["next_step_on"])
        database.execute(
            "UPDATE contacts SET status=?, notes=?, last_contacted_on=?, next_step_on=?, updated_at=? WHERE id=?",
            (status, notes, last, next_on, datetime.now(timezone.utc).isoformat(timespec="seconds"), contact_id),
        )
        return decode(database.execute("SELECT * FROM contacts WHERE id=?", (contact_id,)).fetchone())


def next_step(contact, today=None):
    """Small, explainable guidance rules; all dates are editable and no messages send."""
    today = today or datetime.now(ZoneInfo("America/New_York")).date()
    status = contact["status"]
    last = date.fromisoformat(contact["last_contacted_on"]) if contact["last_contacted_on"] else None
    suggested = (last + timedelta(days=14)).isoformat() if status == "contacted" and last else None
    chosen = contact["next_step_on"]
    effective = chosen or suggested
    actions = {
        "saved": ("Start with a short introduction", "Review their profile, mention one verified connection or interest, and explain what you would like to learn."),
        "contacted": ("Allow time for a reply", "CMU suggests allowing two weeks before one follow-up. Record your outreach date to see a suggested follow-up date."),
        "connected": ("Ask for a conversation", "Thank them for connecting and ask about a specific part of their work or career path."),
        "replied": ("Agree on a time to talk", "Reply to their message, offer a few times, and confirm how you will meet."),
        "scheduled": ("Prepare for your conversation", "Review their background, prepare questions, and confirm the agreed meeting details."),
        "met": ("Thank them and capture a takeaway", "Send a brief thank-you, save what you learned, and record any next step you agreed on."),
        "followed_up": ("Give them space", "One follow-up is recorded. If there is no response, focus on another connection; you can pause this contact."),
        "paused": ("No action planned", "This contact is paused and does not appear in the due list. You can change its status when you have a reason to reconnect."),
    }
    title, body = actions[status]
    timing = "unscheduled"
    if status == "paused":
        timing, effective = "paused", None
    elif effective:
        due = date.fromisoformat(effective)
        timing = "overdue" if due < today else "today" if due == today else "upcoming"
    if status == "contacted" and timing in ("today", "overdue"):
        title, body = "Consider one brief follow-up", "Check for a reply first. If there is none, send one polite follow-up; if it stays unanswered, move on to another connection."
    if status == "scheduled" and timing == "overdue":
        title, body = "Update how the conversation went", "If you met, mark this contact as Met and capture your takeaways. If plans changed, update the date."
    return {"title": title, "body": body, "timing": timing, "date": effective,
            "suggested_date": suggested, "date_is_suggested": bool(effective and not chosen)}


def present(contact, today=None):
    return {**contact, "status_label": STATUSES[contact["status"]], "next_step": next_step(contact, today=today)}
