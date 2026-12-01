"""Pure business rules: no network requests, database, or AI calls.

This is the main learning/editing entry point for Takashi. A match is evidence
to review, never a prediction that someone will reply or offer an internship.
"""

import html
import re
from urllib.parse import urlsplit


CAREERS = {
    "finance": {"label": "Finance", "search": "finance", "terms": ["finance", "financial", "investment", "banking"]},
    "consulting": {"label": "Consulting", "search": "consultant", "terms": ["consultant", "consulting"]},
    "analytics": {"label": "Business analytics", "search": "business analyst", "terms": ["analyst", "analytics", "data analysis"]},
    "sales": {"label": "Sales", "search": "sales", "terms": ["sales", "account executive", "business development"]},
    "startups": {"label": "Startups", "search": "founder", "terms": ["founder", "startup", "entrepreneur"]},
}
LOCATIONS = {"pittsburgh": "Pittsburgh", "dallas": "Dallas", "remote": "Remote / explore across the U.S."}


def clean_text(value):
    """Keep search excerpts as plain text; the frontend also uses textContent."""
    if not isinstance(value, str):
        return ""
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", value)).split())[:1600]


def validate_filters(payload):
    if not isinstance(payload, dict):
        raise ValueError("Choose a career area, location, and search mode.")
    career, location, mode = (payload.get(key) for key in ("career", "location", "mode"))
    # Check types before dictionary membership: malformed JSON must not cause a 500.
    if not isinstance(career, str) or career not in CAREERS:
        raise ValueError("Choose one of the listed career areas.")
    if not isinstance(location, str) or location not in LOCATIONS:
        raise ValueError("Choose one of the listed locations.")
    if mode not in ("live", "demo"):
        raise ValueError("Choose live search or the sample demonstration.")
    return career, location, mode


def build_query(career, location):
    query = f'site:linkedin.com/in/ "Carnegie Mellon" {CAREERS[career]["search"]}'
    # A professional's location does not tell us whether internships are remote.
    # For remote exploration, search broadly and make no remote-job claim.
    if location != "remote":
        query += f' "{LOCATIONS[location]}"'
    return query


def canonical_profile_url(value, demo=False):
    """Accept individual LinkedIn profiles; example.com is allowed only in demo."""
    if not isinstance(value, str):
        return None
    try:
        parts = urlsplit(value)
        if parts.scheme != "https" or parts.username or parts.password or parts.port:
            return None
        hostname = (parts.hostname or "").lower()
        path = parts.path.rstrip("/")
        if demo and hostname == "example.com" and re.fullmatch(r"/people/[a-z0-9-]+", path):
            return f"https://example.com{path}"
        if hostname == "linkedin.com" or hostname.endswith(".linkedin.com"):
            if re.fullmatch(r"/in/[A-Za-z0-9_%\-]+", path):
                return f"https://www.linkedin.com{path.lower()}"
    except ValueError:
        return None
    return None


def rank_profiles(results, career, location, demo=False):
    """Order candidates with a small, visible set of evidence-based rules."""
    candidates, seen = [], set()
    school = r"(?:carnegie mellon(?: university)?|tepper(?: school of business)?)"
    education_pattern = rf"(?:education\s*[:\-]\s*{school}|{school}\s+(?:alum\w*|graduate)|(?:graduated from|degree from)\s+{school})"
    for result in results:
        if not isinstance(result, dict):
            continue
        url = canonical_profile_url(result.get("url"), demo=demo)
        if not url or url in seen:
            continue
        title = clean_text(result.get("title"))
        snippet = clean_text(result.get("description"))
        text = f"{title} {snippet}".lower()
        terms = [term for term in CAREERS[career]["terms"] if re.search(rf"\b{re.escape(term)}\b", text)]
        # A profile with no evidence of the selected career area is not a match.
        if not title or not terms:
            continue
        seen.add(url)
        reasons = [f"Career evidence: {', '.join(terms)}."]
        score = 3
        education = bool(re.search(education_pattern, text))
        if education:
            score += 3
            reasons.append("CMU education is mentioned in the summary; verify it in the profile.")
        elif re.search(school, text):
            score += 1
            reasons.append("A CMU connection is mentioned; alumni status is unconfirmed.")
        else:
            reasons.append("CMU education is not established by this summary.")
        location_mentioned = location != "remote" and LOCATIONS[location].lower() in text
        if location_mentioned:
            score += 1
            reasons.append(f"{LOCATIONS[location]} is mentioned; confirm their current location.")
        elif location == "remote":
            reasons.append("Searching across locations; remote internship availability is unknown.")
        else:
            reasons.append("The selected city is not established by this excerpt.")
        candidates.append({
            "title": title,
            "url": url,
            "summary": snippet or "No summary was provided. Open the profile to review it.",
            "reasons": reasons,
            "education_mentioned": education,
            "location_mentioned": location_mentioned,
            "score": score,
        })
    return sorted(candidates, key=lambda item: (-item["score"], item["title"].casefold()))[:10]
