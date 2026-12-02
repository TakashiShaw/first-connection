"""Pure business rules: no network requests, database, or AI calls.

This is the main learning/editing entry point for Takashi. A match is evidence
to review, never a prediction that someone will reply or offer an internship.
"""

import html
import re
from urllib.parse import urlsplit


CAREERS = {
    "finance": {"label": "Finance", "search": "finance", "terms": ["finance", "financial", "investment", "banking", "private equity"]},
    "consulting": {"label": "Consulting", "search": "consultant", "terms": ["consultant", "consulting"]},
    "analytics": {"label": "Business analytics", "search": '("business analyst" OR "business analytics" OR "data analyst" OR "business intelligence")', "terms": ["analyst", "analytics", "data analysis", "business intelligence"]},
    "sales": {"label": "Sales", "search": "sales", "terms": ["sales", "account executive", "business development"]},
    "startups": {"label": "Startups", "search": "founder", "terms": ["founder", "startup", "entrepreneur"]},
}
LOCATIONS = {"pittsburgh": "Pittsburgh", "dallas": "Dallas", "remote": "Remote / explore across the U.S."}


def clean_text(value):
    """Keep search excerpts as plain text; the frontend also uses textContent."""
    if not isinstance(value, str):
        return ""
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", value)).split())[:1600]


def normalize_careers(value):
    """Accept one area or a bounded list, in the same order as the form."""
    selected = [value] if isinstance(value, str) else value
    if not isinstance(selected, list) or not 1 <= len(selected) <= len(CAREERS):
        raise ValueError("Choose at least one of the listed career areas.")
    if any(not isinstance(area, str) or area not in CAREERS for area in selected):
        raise ValueError("Choose only the listed career areas.")
    return [area for area in CAREERS if area in selected]


def validate_filters(payload):
    if not isinstance(payload, dict):
        raise ValueError("Choose a career area, location, and search mode.")
    location, mode = payload.get("location"), payload.get("mode")
    if "careers" in payload:
        if not isinstance(payload["careers"], list):
            raise ValueError("Choose one or more career areas.")
        careers = normalize_careers(payload["careers"])
    else:
        # Preserve requests from the earlier single-choice form.
        if not isinstance(payload.get("career"), str):
            raise ValueError("Choose at least one of the listed career areas.")
        careers = normalize_careers(payload["career"])
    if not isinstance(location, str) or location not in LOCATIONS:
        raise ValueError("Choose one of the listed locations.")
    if mode not in ("live", "demo"):
        raise ValueError("Choose live search or the sample demonstration.")
    return careers, location, mode


def normalize_keyword(value):
    if not isinstance(value, str) or len(value) > 120:
        raise ValueError("Use a keyword or phrase of up to 120 characters.")
    value = " ".join(value.split()).replace('"', '')
    if not re.fullmatch(r"[\w &’'.,()/+\-]*", value):
        raise ValueError("Use ordinary words or a company name, without URLs or search operators.")
    return value


def keyword_aliases(keyword):
    if keyword.casefold() == "fast":
        return ["Financial Analyst Student Training"]
    if keyword.casefold() in ("student athlete", "student-athlete", "collegiate athlete"):
        return ["student athlete", "student-athlete", "collegiate athlete", "college athlete", "football"]
    return [keyword]


def mentions_keyword(text, keyword):
    # Spaces and hyphens are equivalent for terms such as student-athlete.
    normalized = " " + re.sub(r"[^\w]+", " ", text.casefold()).strip() + " "
    return bool(keyword) and any(
        " " + re.sub(r"[^\w]+", " ", alias.casefold()).strip() + " " in normalized
        for alias in keyword_aliases(keyword)
    )


def build_query(career, location, keywords="", cmu_only=False):
    """School limits are explicit; background influences local ranking only."""
    focus = normalize_keyword(keywords)
    careers = normalize_careers(career)
    query = "site:linkedin.com/in/"
    if focus:
        aliases = keyword_aliases(focus)
        query += " (" + " OR ".join(f'"{alias}"' for alias in aliases) + ")" if len(aliases) > 1 else f' "{aliases[0]}"'
    if cmu_only:
        query += ' "Carnegie Mellon" (education OR alumni OR graduate)'
    alternatives = [CAREERS[area]["search"] for area in careers]
    query += " " + (alternatives[0] if len(alternatives) == 1 else "(" + " OR ".join(alternatives) + ")")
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


def school_pattern(school):
    return r"(?:carnegie mellon(?: university)?|tepper(?: school of business)?)" if "carnegie mellon" in school.casefold() else re.escape(school.casefold())


def mentions_education(text, school):
    """Require an education phrase, excluding negated or unverified mentions."""
    if not school:
        return False
    name = school_pattern(school)
    pattern = rf"(?:education\s*[:\-]\s*{name}|{name}\s+(?:alum\w*|graduate|student)|(?:graduated from|degree from|studied at|attended)\s+{name})"
    for clause in re.split(r"[.;\n]", text.casefold()):
        if re.search(pattern, clause) and not re.search(r"\b(?:not|no|never|unverified|unconfirmed|unknown|unclear)\b", clause):
            return True
    return False


def rank_profiles(results, career, location, demo=False, keywords="", background_keywords=(), school="Carnegie Mellon", cmu_only=False):
    """Order candidates with a small, visible set of evidence-based rules."""
    candidates, seen = [], set()
    careers = normalize_careers(career)
    name_pattern = school_pattern(school)
    school_label = "CMU" if "carnegie mellon" in school.casefold() else school
    for result in results:
        if not isinstance(result, dict):
            continue
        url = canonical_profile_url(result.get("url"), demo=demo)
        if not url or url in seen:
            continue
        title = clean_text(result.get("title"))
        snippet = clean_text(result.get("description"))
        text = f"{title} {snippet}".lower()
        matches = {area: [term for term in CAREERS[area]["terms"] if re.search(rf"\b{re.escape(term)}\b", text)] for area in careers}
        matched_careers = [CAREERS[area]["label"] for area, evidence in matches.items() if evidence]
        terms = list(dict.fromkeys(term for evidence in matches.values() for term in evidence))
        focus_match = mentions_keyword(text, keywords)
        # Explicit keywords broaden discovery beyond the school and career labels.
        # However, we never claim a keyword match when only the query mentions it.
        if not title or (keywords and not focus_match) or (not terms and not focus_match):
            continue
        cmu_education = mentions_education(text, "Carnegie Mellon")
        if cmu_only and not cmu_education:
            continue
        seen.add(url)
        reasons = [f"Career evidence: {', '.join(terms)}."] if terms else ["The selected career area is not established by this summary."]
        if len(careers) > 1 and matched_careers:
            reasons.insert(0, f"Matches selected career areas: {', '.join(matched_careers)}.")
        score = 3 if terms else 0
        if focus_match:
            score += 4
            reasons.insert(0, f"Your search focus appears in the summary: {keywords} (or a related term).")
        overlaps = [keyword for keyword in background_keywords if mentions_keyword(text, keyword)]
        if overlaps:
            score += min(len(overlaps), 3)
            reasons.append(f"Terms also in your profile: {', '.join(overlaps[:3])}. Verify the shared context.")
        education = mentions_education(text, school)
        if education:
            score += 3
            reasons.append(f"{school_label} education is mentioned in the summary; verify it in the profile.")
        elif school and re.search(name_pattern, text):
            score += 1
            reasons.append(f"A {school_label} connection is mentioned; alumni status is unconfirmed.")
        elif school:
            reasons.append(f"{school_label} education is not established by this summary.")
        if cmu_only and not (education and "carnegie mellon" in school.casefold()):
            reasons.append("CMU education is mentioned in the summary; verify it in the profile.")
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
            "matched_careers": matched_careers,
            "education_mentioned": education,
            "cmu_education_mentioned": cmu_education,
            "location_mentioned": location_mentioned,
            "background_overlaps": overlaps,
            "score": score,
        })
    return sorted(candidates, key=lambda item: (-item["score"], item["title"].casefold()))[:10]
