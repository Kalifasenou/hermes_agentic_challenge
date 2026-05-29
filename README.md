# The African Remote Job Hunter

A multi-step [Hermes Agent](https://huggingface.co/NousResearch) that automates remote job hunting for African professionals — **locally, for free, offline-friendly**.

Built by [Kalifa Senou](#about) on Day 2 of a 100-day challenge to land a remote international job from Mali.

> The barrier to remote work isn't skill. It's method. This agent automates the method.

---

## What it does

You give it a target sector and your profile. The agent then runs a 5-step pipeline, deciding each tool call on its own:

1. **`research_companies`** — finds 5 remote-friendly companies for your sector.
2. **`score_company`** — scores each company (0–100) against your profile.
3. **`generate_outreach`** — writes, per company:
   - a LinkedIn connection note (≤ 280 chars)
   - a personalized pitch (≤ 250 words)
   - a public "Day X/100" LinkedIn post
4. **`save_application`** — saves everything to `job_tracker.json` with a `pending → sent → replied` status.
5. **`generate_report`** — writes a Markdown summary (`report_day_X.md`) of the day's actions.

Hermes is the **orchestrator**: it plans the sequence, calls one tool at a time, reads each result, and reasons about the next step. No hard-coded workflow.

```
   USER GOAL: "Run today's hunt. Day 2. Sector: humanitarian data."
        |
        v
  +-----------------+
  |  HERMES AGENT   |  plans + decides ONE tool call per turn
  +-----------------+
        |
        v
  [ research_companies ] -> 5 companies
        |  (loops per company)
        v
  [ score_company ] -> [ generate_outreach ] -> [ save_application ]
        |  (final step)
        v
  [ generate_report ] -> report_day_2.md
```

---

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com) (serves open models locally with an OpenAI-compatible API)
- No paid API key. Runs on modest hardware.

---

## Setup & run

```bash
# 1. Pull an open Hermes model and start the local server
ollama pull hermes3
ollama serve            # serves at http://localhost:11434/v1

# 2. Install the single Python dependency
pip install -r requirements.txt

# 3. Run the agent
python main.py "humanitarian data" 2
#                ^ sector          ^ day in the 100-day challenge
```

Defaults (no args) use the `humanitarian data` sector and `day 2`.

> **First run is slow** — the model loads into memory once. After that it's fast.
> **Connection refused?** Make sure `ollama serve` is still running.

---

## Project structure

| File | Purpose |
|---|---|
| `tools.py` | The 5 agent tools. Docstrings are the contract Hermes reads. |
| `main.py` | The agent loop: builds tool schemas, runs Hermes, dispatches tool calls. |
| `requirements.txt` | One dependency: `openai` (pointed at local Ollama). |
| `job_tracker.json` | *Generated.* Local database of applications (git-ignored). |
| `report_day_*.md` | *Generated.* Daily action reports (git-ignored). |

---

## Notes

- `research_companies` ships with a curated, realistic dataset of remote-friendly orgs so the demo is **100% offline and free**. Swap that block for a real search call (SearXNG, Tavily, etc.) when you're online.
- `score_company` is a deterministic keyword heuristic — the agent never hallucinates a score; it reasons *on top of* a trustworthy number.
- Hard limits (e.g. the 280-char connection note) are enforced in code, so output is always valid regardless of model verbosity.

---

## Roadmap

- [ ] Real web search in `research_companies` (self-hosted SearXNG).
- [ ] LinkedIn API to auto-advance `pending → sent`.
- [ ] Small web dashboard for the 100-day funnel.
- [ ] Multi-profile support.

---

## About

I'm **Kalifa Senou**, a data analyst and Python developer from Mali (Bamako & Nioro du Sahel). For 5+ years I've built data-collection systems for NGOs — Welthungerhilfe, LuxDev, the RGPH5 census — with KoboToolbox, ODK, Python and SPSS. This project is part of my journey to remote work, built in public.

## License

MIT
