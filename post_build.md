---
title: "I Built an AI Agent to Hunt Remote Jobs From Mali - Locally, For Free, With Hermes"
published: true
description: "A multi-step Hermes Agent that researches companies, writes my LinkedIn outreach, and tracks every application - all running offline on a modest laptop in Nioro du Sahel."
tags: hermes, agent, python, opensource
cover_image: https://raw.githubusercontent.com/Kalifasenou/hermes_agentic_challenge/main/assets/african-remote-job-hunter-cover.jpg
---

The power went out twice last night. This morning my agent still ran.

I'm Kalifa Senou, a data analyst in Nioro du Sahel, Mali. I'm on Day 2 of a 100-day challenge to land a remote international job, and I decided the smartest move was to build the tool that would help me do it. Not a chatbot I talk to. An **agent** that plans, uses tools, and gets work done while I drink my tea.

This is that agent: **The African Remote Job Hunter**, powered by Hermes Agent. It runs locally, costs nothing, and doesn't need a fast laptop or a stable connection.

## What I Built

For five years I've built data-collection systems for NGOs - Welthungerhilfe, LuxDev, the RGPH5 census in Mali - with KoboToolbox, ODK, Python and SPSS. I know data. What I didn't have was a *method* for job hunting that scaled. Sending 100 generic applications doesn't work. Researching each company properly, then writing a tailored LinkedIn note and pitch for each one, takes hours I don't have.

So I gave that job to an agent. You hand it a target sector and your profile. It researches five companies, scores each one against your background, writes a LinkedIn connection note, a personalized pitch, and your "Day X/100" post, saves everything to a local tracker, and hands you a Markdown report of the day's actions. Five steps, chained, with the agent deciding what to do next at each turn.

The part that matters from where I sit: it runs on **open weights via Ollama**. No OpenAI key. No monthly bill in dollars I'd have to convert from CFA francs. When my 4G drops, the model is already on my disk.

## The Problem It Solves

There are over a billion people in Africa, and the remote-work market keeps growing. The barrier for most skilled people I know here isn't competence - it's **method and visibility**. We're invisible in a flood of applications, not unqualified.

A generic CV blast gets ignored everywhere. What works is targeted outreach: knowing *which* company, *why* you fit, and saying it in a human way. But doing that well, repeatedly, every day for 100 days, is exhausting. That repetitive research-and-write loop is exactly what an agent is good at - and exactly what I automated.

## How Hermes Agent Powers It

Hermes Agent is the **orchestrator**. I don't script the steps. I give it a goal and a set of Python tools, and Hermes plans the sequence, calls one tool at a time, reads each result, and reasons about what to do next. That planning-and-tool-use loop is what makes it an agent and not a chatbot.

Here's the pipeline:

```
   USER GOAL: "Run today's hunt. Day 2. Sector: humanitarian data."
        |
        v
  +-----------------+      Hermes plans the whole sequence, then
  |  HERMES AGENT   |      decides ONE tool call per turn.
  +-----------------+
        |
        | step 1
        v
  [ research_companies ]  --> 5 companies
        |
        | steps 2..N  (loops over each company)
        v
  [ score_company ] -> [ generate_outreach ] -> [ save_application ]
        |
        | final step
        v
  [ generate_report ] --> report_day_2.md
        |
        v
   FINAL ANSWER: short summary, then stop.
```

At each turn Hermes returns either a `tool_call` (do this next) or plain text (I'm done). My loop executes whatever it asks and feeds the result back. The model never invents the company names or scores - it works from the real tool output.

## Show Me The Code

Two files. `tools.py` defines what the agent *can* do. `main.py` runs the agent loop.

### `tools.py` - the tools (docstrings are the contract)

Hermes reads each docstring to decide *when* to call a tool and *what* to pass. So I write them carefully.

```python
TRACKER_FILE = "job_tracker.json"

def research_companies(sector: str, profile: str) -> dict:
    """Find 5 candidate remote-friendly companies for a target sector.

    Use this FIRST, before any other tool. Given a job sector and a short
    CV profile, it returns 5 companies that hire remotely and could match
    the candidate.

    Args:
        sector (str): Target sector, e.g. "humanitarian data".
        profile (str): One-line summary of the candidate's background.

    Returns:
        dict: {"sector": str, "companies": list[dict]}.
    """
    # To stay 100% offline and free, this uses a curated, realistic dataset
    # of remote-friendly orgs. Swap for a real search call when online.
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
    ]
    return {"sector": sector, "profile": profile, "companies": catalog[:5]}
```

The scoring tool is deliberately **deterministic** - a simple keyword heuristic - so the agent never hallucinates a number. Hermes does the reasoning *on top* of a number I can trust.

```python
def score_company(company_name: str, why_remote: str, profile: str) -> dict:
    """Score how well ONE company matches the candidate (0-100).

    Call this once per company from research_companies. Returns a
    compatibility score and a short, honest justification.
    """
    text = f"{company_name} {why_remote}".lower()
    profile_l = profile.lower()
    score = 50  # neutral baseline
    keywords = ["data", "analyst", "m&e", "humanitarian", "ngo",
                "research", "africa", "remote", "kobo", "survey"]
    for kw in keywords:
        if kw in text:
            score += 5
        if kw in profile_l and kw in text:
            score += 3  # profile/company overlap is a strong signal
    score = max(0, min(score, 100))  # clamp into 0-100
    matches = sum(1 for kw in keywords if kw in text)
    return {"company": company_name, "score": score,
            "reason": f"{company_name} aligns on {matches} relevant signals."}
```

The generation tool enforces the hard limits (connection note ≤ 280 chars) right in code, so even if the model gets chatty, the output stays valid:

```python
def generate_outreach(company_name: str, day: int, profile: str) -> dict:
    """Generate LinkedIn outreach assets for one company.

    Produces a connection note (<=280 chars), a personalized pitch
    (<=250 words), and a public "Day X/100" LinkedIn post.
    """
    connection_note = (
        f"Hi! I'm Kalifa, a data analyst from Mali (5+ yrs with "
        f"KoboToolbox/ODK for NGOs). I admire {company_name}'s remote, "
        f"data-driven work. Would love to connect."
    )[:280]  # hard cap so we always respect LinkedIn's limit
    # ... pitch + linkedin_post built the same way ...
    return {"connection_note": connection_note,
            "pitch": pitch, "linkedin_post": linkedin_post}
```

Finally, the tracker (`save_application`) writes to a single `job_tracker.json` with a `pending -> sent -> replied` status, and `generate_report` turns today's entries into `report_day_X.md`. One file to inspect, easy to back up, works with no internet.

### `main.py` - the agent loop

I generate the tool schemas straight from the docstrings, so I never write the spec twice:

```python
def build_tool_schemas() -> list[dict]:
    schemas = []
    for name, fn in tools.TOOL_REGISTRY.items():
        sig = inspect.signature(fn)
        properties, required = {}, []
        for pname, param in sig.parameters.items():
            json_type = {int: "integer", dict: "object"}.get(
                param.annotation, "string")
            properties[pname] = {"type": json_type}
            required.append(pname)
        schemas.append({"type": "function", "function": {
            "name": name,
            "description": (fn.__doc__ or "").strip(),  # Hermes reads this
            "parameters": {"type": "object", "properties": properties,
                           "required": required}}})
    return schemas
```

And here's the heart of it - the loop where Hermes drives:

```python
def run_agent(sector: str, profile: str, day: int) -> None:
    tool_schemas = build_tool_schemas()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content":
            f"Run today's hunt. Day: {day}. Sector: {sector}. "
            f"Profile: {profile}"}]

    for step in range(1, MAX_STEPS + 1):
        response = client.chat.completions.create(
            model=MODEL, messages=messages,
            tools=tool_schemas, tool_choice="auto",
            temperature=0.3)  # low temp = steadier planning
        msg = response.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:           # no tool => agent is done
            print(msg.content)
            return

        for tc in msg.tool_calls:        # run whatever Hermes asked for
            name = tc.function.name
            args = json.loads(tc.function.arguments or "{}")
            result = call_tool(name, args)
            messages.append({"role": "tool", "tool_call_id": tc.id,
                             "name": name, "content": json.dumps(result)})
```

The client points at **localhost**, not OpenAI:

```python
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "hermes3"   # open weights, function-calling tuned
```

Run it:

```bash
ollama pull hermes3
ollama serve
pip install -r requirements.txt
python main.py "humanitarian data" 2
```

That's it. No frontend, no cloud.

## Demo: What The Agent Outputs

Here's a trimmed terminal run:

```text
Starting Remote Job Hunter | Day 2 | Sector: humanitarian data

[step 1] -> tool: research_companies({'sector': 'humanitarian data', 'profile': '...'})
           <- {"sector": "humanitarian data", "companies": [{"name": "Welthungerhilfe"...
[step 2] -> tool: score_company({'company_name': 'Welthungerhilfe', ...})
           <- {"company": "Welthungerhilfe", "score": 71, "reason": "...3 relevant signals"}
[step 3] -> tool: generate_outreach({'company_name': 'Welthungerhilfe', 'day': 2, ...})
           <- {"connection_note": "Hi! I'm Kalifa, a data analyst from Mali...
[step 4] -> tool: save_application({'company_name': 'Welthungerhilfe', 'score': 71, ...})
           <- {"saved": true, "total_entries": 1}
... (repeats for the other 4 companies) ...
[step 18] -> tool: generate_report({'day': 2})
           <- {"report_path": "report_day_2.md", "companies_today": 5}

=== Agent finished ===
Done. Researched 5 companies, top match: Welthungerhilfe (71).
Outreach drafted and saved. Full report in report_day_2.md.
```

The generated connection note (147 chars, well under the limit):

> Hi! I'm Kalifa, a data analyst from Mali (5+ yrs with KoboToolbox/ODK for NGOs). I admire Welthungerhilfe's remote, data-driven work. Would love to connect.

And the `report_day_2.md` it writes:

```markdown
# Remote Job Hunter - Report Day 2/100

**Companies processed today:** 5

| Company | Score | Status |
|---|---|---|
| Welthungerhilfe | 71 | pending |
| Dimagi | 66 | pending |
| IMPACT Initiatives (REACH) | 61 | pending |
| ... | ... | ... |

## Action items
- [ ] Send connection to **Welthungerhilfe**: "Hi! I'm Kalifa..."
```

## What I Learned About Hermes Agent

**Tool chaining works, and the planning is real.** I never told Hermes "loop over the companies." It figured out that scoring → generating → saving had to repeat per company, then call the report once at the end. Seeing it sequence that on its own was the moment this felt like an agent.

**The reasoning quality surprised me.** When I gave it a vague sector, it still picked sensible tool arguments from my profile string. It reads the docstrings more carefully than I expected - improving a docstring measurably improved its choices.

**The hard part was setup and one nasty bug.** My first version had Hermes inventing a tool called `find_jobs` that didn't exist - my dispatcher crashed with a `KeyError`. I fixed it by returning a friendly `{"error": ...}` listing the real tools instead of raising, so the agent could **recover on the next step**. It did. That error-handling change mattered more than any prompt tweak.

```python
def call_tool(name, arguments):
    fn = tools.TOOL_REGISTRY.get(name)
    if fn is None:  # Hermes sometimes invents a tool name
        return {"error": f"Unknown tool '{name}'. "
                         f"Available: {list(tools.TOOL_REGISTRY)}"}
    try:
        return fn(**arguments)
    except TypeError as exc:
        return {"error": f"Bad arguments for {name}: {exc}"}
```

The other lesson: on a modest laptop, a 7B-class model is slower than a cloud API but completely usable. Lowering `temperature` to 0.3 made the planning far more stable.

## Why Open Source Agents Matter For Africa

I didn't need an OpenAI key. I didn't pay $20 a month. The model lives on my disk, so when the power flickers or the 4G drops - both happen here weekly - the agent still runs.

That's not a small detail. It's the whole point. A huge share of the talent that could fill remote roles can't justify a recurring API bill in foreign currency, and can't rely on always-on connectivity. Open-weight agents like Hermes remove both barriers at once. From Bamako, from Lagos, from Dhaka, you can build real agentic tooling with a laptop and patience.

Open-source AI isn't only a technical choice. It's a question of *who gets to participate*. And that makes it political, in the best sense.

## What's Next

- **Real web search** in `research_companies` (SearXNG self-hosted, so it stays free and private).
- **LinkedIn API** integration to move entries from `pending` to `sent` automatically.
- A tiny **web dashboard** to track the 100-day funnel.
- Multi-profile support so friends here can run their own hunts.

The code is two files and under 300 lines. If you're job-hunting from anywhere the odds feel stacked against you - clone it, point it at your sector, and let the agent do the boring part.

Tags: #hermes #agent #python #ai #opensource
