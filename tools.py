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
# Tool registry: maps tool name -> callable. main.py uses this to dispatch
# whatever Hermes decides to call.
# ---------------------------------------------------------------------------
TOOL_REGISTRY = {
    "research_companies": research_companies,
    "score_company": score_company,
}
