import re
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from urllib.parse import quote_plus

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0 Safari/537.36"
}

PORTALS = {
    "LinkedIn": ["linkedin.com/posts", "linkedin.com/jobs/view"],
    "Indeed": ["indeed.com"],
    "Dice": ["dice.com"],
    "ZipRecruiter": ["ziprecruiter.com"],
    "Glassdoor": ["glassdoor.com"],
    "Monster": ["monster.com"],
    "CareerBuilder": ["careerbuilder.com"],
    "SimplyHired": ["simplyhired.com"],
    "Wellfound": ["wellfound.com/jobs"],
    "Company career pages (Greenhouse)": ["boards.greenhouse.io"],
    "Company career pages (Lever)": ["jobs.lever.co"],
    "Company career pages (Ashby)": ["jobs.ashbyhq.com"],
}

DEFAULT_KEYWORDS = ["Java Developer", "C2C", "Corp to Corp", "Bench Sales", "W2", "Hotlist"]

def _email(text):
    return "; ".join(sorted(set(re.findall(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', text or ""))))

def _date(value):
    if not value:
        return None
    try:
        from email.utils import parsedate_to_datetime
        d = parsedate_to_datetime(value)
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(timezone.utc)
    except Exception:
        return None

def _portal_query(portal, domains, keywords, location):
    # Require Java role and one C2C/contract/recruiter-related term.
    role = '"Java Developer"'
    terms = [k.strip() for k in keywords if k.strip() and k.lower() not in ("java developer", "java")]
    alternatives = " OR ".join(f'"{t}"' if " " in t else t for t in terms)
    domain_part = " OR ".join(f"site:{d}" for d in domains)
    return f'{domain_part} {role} ({alternatives}) ("{location}" OR USA OR US)'

def search_all_portals(hours=24, max_results=25, keywords=None, location="United States", selected_portals=None):
    keywords = keywords or DEFAULT_KEYWORDS
    selected_portals = selected_portals or list(PORTALS.keys())
    freshness = "Day" if int(hours) <= 24 else "Week"
    cutoff = datetime.now(timezone.utc) - timedelta(hours=int(hours))
    results, errors = [], []

    for portal in selected_portals:
        domains = PORTALS.get(portal)
        if not domains:
            continue
        query = _portal_query(portal, domains, keywords, location)
        try:
            response = requests.get(
                "https://www.bing.com/search",
                params={
                    "q": query,
                    "format": "rss",
                    "count": min(max(int(max_results), 1), 50),
                    "freshness": freshness,
                },
                headers=HEADERS,
                timeout=25,
            )
            response.raise_for_status()
            root = ET.fromstring(response.content)
            portal_rows = 0
            for item in root.findall(".//item"):
                title = item.findtext("title", default="")
                description = item.findtext("description", default="")
                url = item.findtext("link", default="")
                pub_date = item.findtext("pubDate", default="")
                if not url:
                    continue
                parsed = _date(pub_date)
                if parsed and parsed < cutoff:
                    continue
                results.append({
                    "published": pub_date or "Date not provided — verify manually",
                    "portal": portal,
                    "source": "Public web index",
                    "title": title,
                    "company": "",
                    "location": location,
                    "match_type": "Java/C2C keyword match — verify details",
                    "date_verified": "Search timestamp available" if parsed else "Manual verification required",
                    "snippet": re.sub(r"<[^>]+>", " ", description).strip(),
                    "url": url,
                    "emails": _email(title + " " + description),
                })
                portal_rows += 1
            if portal_rows == 0:
                errors.append(f"{portal}: no public indexed results returned for this query.")
        except Exception as exc:
            errors.append(f"{portal}: {exc}")
    # De-duplicate by URL, preserving first portal match.
    seen, unique = set(), []
    for row in results:
        url = row.get("url", "")
        if url and url not in seen:
            seen.add(url)
            unique.append(row)
    unique.sort(key=lambda r: (_date(r.get("published")) is not None, _date(r.get("published")) or datetime.min.replace(tzinfo=timezone.utc)), reverse=True)
    return unique, errors
