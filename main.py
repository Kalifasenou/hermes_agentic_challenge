"""
main.py
========
"The African Remote Job Hunter" - a multi-step Hermes Agent.

Hermes Agent is the ORCHESTRATOR. We give it a goal and a set of tools
(defined in tools.py). Hermes plans, decides which tool to call next,
reads each result, and reasons about what to do after. We just run the
loop and execute whatever it asks for.

Runs locally via Ollama (OpenAI-compatible API) with an open Hermes model:
    ollama pull hermes3
    ollama serve            # exposes http://localhost:11434/v1

No paid API key. No frontend. Just:  python main.py

Author: Kalifa SENOU - Mali
"""

import inspect
import json
import sys

from openai import OpenAI  # OpenAI client, pointed at the LOCAL Ollama server

import tools

# ---------------------------------------------------------------------------
# Config. Everything points to localhost. The "api_key" is a dummy string
# because Ollama ignores it - but the client library requires a value.
# ---------------------------------------------------------------------------
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "hermes3"          # open weights, function-calling tuned
MAX_STEPS = 12             # safety cap so the agent loop can't run forever


# ---------------------------------------------------------------------------
# Build OpenAI-style tool schemas straight from the Python docstrings.
# Hermes reads "description" to decide WHEN to call each tool, so we feed it
# the real docstring instead of hand-writing JSON twice.
# ---------------------------------------------------------------------------
def build_tool_schemas() -> list[dict]:
    schemas = []
    for name, fn in tools.TOOL_REGISTRY.items():
        sig = inspect.signature(fn)
        properties, required = {}, []
        for pname, param in sig.parameters.items():
            # Map a few Python types to JSON-schema types; default to string.
            json_type = {int: "integer", dict: "object"}.get(
                param.annotation, "string"
            )
            properties[pname] = {"type": json_type}
            required.append(pname)
        schemas.append({
            "type": "function",
            "function": {
                "name": name,
                "description": (fn.__doc__ or "").strip(),
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        })
    return schemas


def call_tool(name: str, arguments: dict):
    """Dispatch a tool call coming from Hermes to the real Python function."""
    fn = tools.TOOL_REGISTRY.get(name)
    if fn is None:
        # Hermes occasionally invents a tool name; we report it instead of
        # crashing, so the agent can recover on the next step.
        return {"error": f"Unknown tool '{name}'. "
                         f"Available: {list(tools.TOOL_REGISTRY)}"}
    try:
        return fn(**arguments)
    except TypeError as exc:
        return {"error": f"Bad arguments for {name}: {exc}"}


# ---------------------------------------------------------------------------
# The agent loop. This is the heart of the program.
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are the Remote Job Hunter Agent.
Your goal: help an African data analyst land a remote job by completing
this pipeline IN ORDER, for the given day of a 100-day challenge:

1. research_companies(sector, profile) -> get 5 companies.
2. For EACH company: score_company(...), then generate_outreach(...),
   then save_application(...).
3. generate_report(day) at the very end.

Call ONE tool at a time. Use the real results returned to you - never
invent company names or scores. When the report is generated, reply with
a short final summary and stop.
"""


def run_agent(sector: str, profile: str, day: int) -> None:
    tool_schemas = build_tool_schemas()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content":
            f"Run today's hunt. Day: {day}. Sector: {sector}. "
            f"Profile: {profile}"},
    ]

    for step in range(1, MAX_STEPS + 1):
        # Ask Hermes what to do next. It either calls a tool or talks.
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tool_schemas,
            tool_choice="auto",
            temperature=0.3,  # low temp = steadier planning, fewer surprises
        )
        msg = response.choices[0].message
        messages.append(msg)

        # No tool call => the agent is done and gave us its final answer.
        if not msg.tool_calls:
            print(f"\n=== Agent finished (step {step}) ===")
            print(msg.content)
            return

        # Execute every tool Hermes requested this turn, feed results back.
        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments or "{}")
            print(f"[step {step}] -> tool: {name}({args})")

            result = call_tool(name, args)
            print(f"           <- {json.dumps(result)[:120]}...")

            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "name": name,
                "content": json.dumps(result),
            })

    print("Reached MAX_STEPS without a final answer. Check job_tracker.json.")


# ---------------------------------------------------------------------------
# Entry point. Defaults match my real profile; override via CLI args.
# Usage: python main.py "humanitarian data" 2
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    default_profile = (
        "Data analyst & Python developer from Mali, 5+ years building "
        "data-collection systems for NGOs with KoboToolbox, ODK, Python, SPSS."
    )
    sector = sys.argv[1] if len(sys.argv) > 1 else "humanitarian data"
    day = int(sys.argv[2]) if len(sys.argv) > 2 else 2

    print(f"Starting Remote Job Hunter | Day {day} | Sector: {sector}\n")
    try:
        run_agent(sector=sector, profile=default_profile, day=day)
    except Exception as exc:  # noqa: BLE001 - surface connection issues clearly
        print(f"\n[!] Error: {exc}")
        print("Is Ollama running?  ->  ollama serve  (then: ollama pull hermes3)")
