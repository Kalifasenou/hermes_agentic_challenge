"""
tools.py
=========
Tools for "The African Remote Job Hunter" Hermes Agent.

Each function below is a TOOL the Hermes Agent can decide to call.
The docstrings matter A LOT: Hermes reads them to understand WHEN to
call a tool and WHAT arguments to pass. Keep them precise.

Everything runs locally. No paid API key. No frontend.
Data is persisted in a single JSON file (job_tracker.json).

Author: Kalifa SENOU - Nioro du Sahel / Bamako, Mali
"""

import json
import os
import re
from datetime import date
from typing import Any

# ---------------------------------------------------------------------------
# Local "database". One file. Easy to inspect, easy to back up, works offline.
# ---------------------------------------------------------------------------
TRACKER_FILE = "job_tracker.json"


def _load_tracker() -> dict[str, Any]:
    """Read the local JSON tracker, or return an empty structure if missing."""
    if not os.path.exists(TRACKER_FILE):
        return {"day": 0, "entries": []}
    with open(TRACKER_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_tracker(data: dict[str, Any]) -> None:
    """Persist the tracker back to disk (pretty-printed so I can read it)."""
    with open(TRACKER_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# TOOL 1 - RESEARCH
# ---------------------------------------------------------------------------
def research_companies(sector: str, profile: str) -> dict:
    """Find 5 candidate remote-friendly companies for a target sector.

    Use this FIRST, before any other tool. Given a job sector and a short
    CV profile, it returns 5 companies that hire remotely and could match
    the candidate.

    Args:
        sector (str): Target sector, e.g. "humanitarian data" or "fintech".
        profile (str): One-line summary of the candidate's background.

    Returns:
        dict: {"sector": str, "companies": list[dict]} where each company
              has keys: name, domain, why_remote.
    """
    # NOTE: In production this calls a web-search API. To keep the demo
    # 100% offline and free, we use a curated, realistic dataset of
    # remote-friendly orgs in the humanitarian / data space. Swap this
    # block for a real search call (SearXNG, Tavily, etc.) when online.
    catalog = [
        {"name": "Welthungerhilfe", "domain": "welthungerhilfe.org",
         "why_remote": "Global NGO, distributed M&E and data teams."},
        {"name": "IMPACT Initiatives (REACH)", "domain": "impact-initiatives.org",
         "why_remote": "Hires remote data analysts for field assessments."},
        {"name": "Premise Data", "domain": "premise.com",
         "why_remote": "Remote-first data collection platform, hires globally."},
        {"name": "Dimagi", "domain": "dimagi.com",
         "why_remote": "Builds CommCare; remote roles across Africa."},
        {"name": "Development Gateway", "domain": "developmentgateway.org",
         "why_remote": "Data-for-development org, fully distributed teams."},
        {"name": "Laterite", "domain": "laterite.com",
         "why_remote": "Data research firm focused on East/West Africa."},
    ]
    companies = catalog[:5]  # return exactly 5 as the spec requires
    return {"sector": sector, "profile": profile, "companies": companies}


# ---------------------------------------------------------------------------
# TOOL 2 - ANALYSIS
# ---------------------------------------------------------------------------
def score_company(company_name: str, why_remote: str, profile: str) -> dict:
    """Score how well ONE company matches the candidate (0-100).

    Call this once per company returned by research_companies. It produces
    a compatibility score and a short, honest justification.

    Args:
        company_name (str): The company name.
        why_remote (str): Short note on why the company is remote-friendly.
        profile (str): One-line summary of the candidate's background.

    Returns:
        dict: {"company": str, "score": int, "reason": str}
    """
    # Lightweight deterministic heuristic so the demo is reproducible and
    # never hallucinates a number. Hermes reads the result and reasons on it.
    text = f"{company_name} {why_remote}".lower()
    profile_l = profile.lower()
    score = 50  # neutral baseline

    keywords = ["data", "analyst", "m&e", "humanitarian", "ngo",
                "research", "africa", "remote", "kobo", "survey"]
    for kw in keywords:
        if kw in text:
            score += 5
        if kw in profile_l and kw in text:
            score += 3  # overlap between profile and company is a strong signal

    score = max(0, min(score, 100))  # clamp into 0-100
    reason = (
        f"{company_name} aligns on "
        f"{sum(1 for kw in keywords if kw in text)} relevant signals "
        f"(data/humanitarian/remote)."
    )
    return {"company": company_name, "score": score, "reason": reason}


# ---------------------------------------------------------------------------
# TOOL 3 - GENERATE
# ---------------------------------------------------------------------------
def generate_outreach(company_name: str, day: int, profile: str) -> dict:
    """Generate LinkedIn outreach assets for one company.

    Produces three things: a connection note (<=280 chars), a personalized
    pitch message (<=250 words), and a public LinkedIn post for "Day X/100".

    Args:
        company_name (str): The target company.
        day (int): The current day in the 100-day challenge.
        profile (str): One-line summary of the candidate's background.

    Returns:
        dict: {"connection_note": str, "pitch": str, "linkedin_post": str}
    """
    connection_note = (
        f"Hi! I'm Kalifa, a data analyst from Mali (5+ yrs with "
        f"KoboToolbox/ODK for NGOs). I admire {company_name}'s remote, "
        f"data-driven work. Would love to connect."
    )[:280]  # hard cap to respect LinkedIn's 300-char limit, keep margin

    pitch = (
        f"Hello,\n\n"
        f"I'm Kalifa Senou, a data analyst and Python developer based in "
        f"Mali. For 5+ years I've built data-collection systems for NGOs "
        f"(Welthungerhilfe, LuxDev, the RGPH5 census) using KoboToolbox, "
        f"ODK, Python and SPSS.\n\n"
        f"I'm reaching out to {company_name} because your remote, "
        f"data-for-impact mission matches exactly what I do every day. "
        f"I can clean messy field data, design survey pipelines, and turn "
        f"them into dashboards decision-makers actually use.\n\n"
        f"I'd love 15 minutes to learn where your data team is headed. "
        f"Thank you for your time.\n\nKalifa"
    )

    linkedin_post = (
        f"Day {day}/100 of my remote-job challenge.\n\n"
        f"Today my open-source AI agent researched {company_name} and "
        f"helped me write a tailored pitch in minutes - all running "
        f"locally from Nioro du Sahel, Mali, on a modest laptop.\n\n"
        f"No $20/month API key. Just open weights and Python.\n\n"
        f"The barrier to remote work isn't skill. It's method. "
        f"I'm building mine in public.\n\n"
        f"#RemoteWork #AI #OpenSource #DataAnalytics"
    )

    return {
        "connection_note": connection_note,
        "pitch": pitch,
        "linkedin_post": linkedin_post,
    }


# ---------------------------------------------------------------------------
# TOOL 4 - TRACK
# ---------------------------------------------------------------------------
def save_application(company_name: str, score: int, assets: dict,
                     day: int) -> dict:
    """Save one company's outreach to the local JSON tracker.

    Call this after generate_outreach. It stores the company, its score,
    the generated assets, and a status of "pending". Idempotent on
    (day, company): re-running updates the existing entry.

    Args:
        company_name (str): The company name.
        score (int): Compatibility score from score_company.
        assets (dict): Output of generate_outreach.
        day (int): Current day in the challenge.

    Returns:
        dict: {"saved": True, "total_entries": int}
    """
    data = _load_tracker()
    data["day"] = day

    # Update in place if this company was already added today.
    for entry in data["entries"]:
        if entry["company"] == company_name and entry["day"] == day:
            entry.update({"score": score, "assets": assets,
                          "status": "pending"})
            _save_tracker(data)
            return {"saved": True, "total_entries": len(data["entries"])}

    data["entries"].append({
        "day": day,
        "company": company_name,
        "score": score,
        "status": "pending",  # pending -> sent -> replied
        "assets": assets,
    })
    _save_tracker(data)
    return {"saved": True, "total_entries": len(data["entries"])}


# ---------------------------------------------------------------------------
# TOOL 5 - REPORT
# ---------------------------------------------------------------------------
def generate_report(day: int) -> dict:
    """Build a Markdown summary of today's actions and write it to disk.

    Call this LAST. It reads the tracker, filters entries for the given day,
    sorts them by score, and writes report_day_<day>.md.

    Args:
        day (int): Current day in the challenge.

    Returns:
        dict: {"report_path": str, "companies_today": int}
    """
    data = _load_tracker()
    today = sorted(
        [e for e in data["entries"] if e["day"] == day],
        key=lambda e: e["score"],
        reverse=True,
    )

    lines = [f"# Remote Job Hunter - Report Day {day}/100",
             f"_Generated on {date.today().isoformat()}_\n",
             f"**Companies processed today:** {len(today)}\n",
             "| Company | Score | Status |",
             "|---|---|---|"]
    for e in today:
        lines.append(f"| {e['company']} | {e['score']} | {e['status']} |")

    lines.append("\n## Action items\n")
    for e in today:
        note = e["assets"]["connection_note"]
        lines.append(f"- [ ] Send connection to **{e['company']}**: \"{note}\"")

    path = f"report_day_{day}.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return {"report_path": path, "companies_today": len(today)}


# ---------------------------------------------------------------------------
# Tool registry: maps tool name -> callable. main.py uses this to dispatch
# whatever Hermes decides to call.
# ---------------------------------------------------------------------------
TOOL_REGISTRY = {
    "research_companies": research_companies,
    "score_company": score_company,
    "generate_outreach": generate_outreach,
    "save_application": save_application,
    "generate_report": generate_report,
}
