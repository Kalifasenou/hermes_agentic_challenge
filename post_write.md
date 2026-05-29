---
title: "I'm a Data Analyst in Mali. I Used an Open Source AI Agent to Hunt for Remote Jobs. Here's What Happened."
published: true
description: "A personal, honest account of building a local Hermes Agent to hunt remote jobs from Nioro du Sahel, Mali - what worked, what failed, and why open-source AI matters beyond the code."
tags: hermes, agent, ai, opensource
cover_image: https://raw.githubusercontent.com/Kalifasenou/hermes_agentic_challenge/main/assets/mali-open-source-agent-cover.png
---

It's 7 AM in Nioro du Sahel, Mali. The power cut out twice last night. My internet is 4G and unpredictable. And I'm about to run an AI agent that will research companies, write me LinkedIn messages, and track my job applications - all locally, all free.

I want to be honest with you before anything else: I'm not a native English speaker. My laptop is not new. And I'm only on Day 2 of a 100-day challenge to land a remote international job. I'm not writing this from a position of having figured everything out. I'm writing it from the middle of trying.

## The Real Problem With Remote Job Hunting From Africa

People assume the barrier is skill. It isn't. I've spent 5+ years building data-collection systems for NGOs - Welthungerhilfe, LuxDev, the RGPH5 census - with KoboToolbox, ODK, Python and SPSS. I can clean a messy field dataset and turn it into something a decision-maker actually uses. The skill is there. So is it for thousands of people I know across the continent.

The real barriers are quieter. The first is **method**. Firing off 100 identical applications into the void does nothing. What works is targeted outreach - knowing which company, why you fit, and saying it like a human. But doing that *well, every single day*, is slow and draining.

The second is **invisibility**. We're not unqualified. We're unseen, buried under thousands of generic applications, often filtered out before a person ever reads our name.

I've been using a framework I think of as the "100× method": instead of mass-applying, you make a high number of *intentional, personalized* contacts over time - research, connect, pitch, follow up, track, repeat. It works. But the repetition is brutal to sustain by hand. That's the gap I wanted to close.

## Enter Hermes Agent: Why Open Source Changes The Game

Let me explain what an agent is, simply, because it took me a while to really get it.

A chatbot answers. You ask, it replies, the conversation ends. An **agent** acts. You give it a goal, and it figures out the *steps*, uses *tools* to do real work, looks at the results, and decides what to do next - on its own. Think of a chatbot as someone who answers your question, and an agent as an assistant who actually goes and does the errands.

I chose Hermes Agent for one reason that matters more than benchmarks: it's **open source and runs locally**. The model weights live on my disk. There's no API key, no monthly bill in dollars I'd have to convert from CFA francs, and no dependence on a connection that drops twice a day.

Here's the simplest way I can draw the difference:

```
CHATBOT:   You ask  ->  it answers  ->  done.

AGENT:     You give a goal
              -> it makes a PLAN
              -> it uses TOOLS (search, write, save)
              -> it reads the OUTPUT
              -> it decides the next step
              -> ... until the goal is met.
```

That loop - plan, tool, read, decide - is the whole magic. And with Hermes, that loop runs in my room in Nioro, not in a data center I'm renting by the token.

## Setting It Up: The Honest Version

Here's the real version, including where I got stuck.

First, install [Ollama](https://ollama.com), which serves open models locally with an OpenAI-compatible API:

```bash
# pull an open Hermes model and start the local server
ollama pull hermes3
ollama serve            # now serving at http://localhost:11434/v1
```

Then a single Python dependency:

```bash
pip install openai
```

**Where I got stuck #1:** my first run hung for what felt like forever, and I assumed the code was broken. It wasn't. On my modest laptop, the model was just *loading into memory the first time*. The fix was patience - and lowering my expectations on speed. The first response is slow; after that it's fine.

**Where I got stuck #2:** I kept getting connection-refused errors. Embarrassingly simple cause - I'd closed the terminal running `ollama serve`. The agent has nothing to talk to if the server isn't up. Now my code prints a clear hint when that happens:

```python
except Exception as exc:
    print(f"\n[!] Error: {exc}")
    print("Is Ollama running? -> ollama serve (then: ollama pull hermes3)")
```

My "Hello World" for the agent was tiny - just confirming it could see my tools and pick the right first one:

```bash
python main.py "humanitarian data" 2
# [step 1] -> tool: research_companies({'sector': 'humanitarian data', ...})
```

When I saw that first line print - the agent *choosing* to call `research_companies` because I told it to start there - I actually said "yes" out loud to an empty room.

## What I Built: The Remote Job Hunter Agent

The agent does my daily job-hunt in five chained steps: research five companies, score each against my profile, write the LinkedIn outreach for each, save everything to a local file, and produce a Markdown report of the day's actions.

The tool I'm proudest of is the one that writes my outreach - because it puts the hard limits *in code*, so the message is always valid no matter how chatty the model gets:

```python
def generate_outreach(company_name: str, day: int, profile: str) -> dict:
    """Generate LinkedIn outreach assets for one company.

    Produces a connection note (<=280 chars), a personalized pitch,
    and a public "Day X/100" LinkedIn post.
    """
    connection_note = (
        f"Hi! I'm Kalifa, a data analyst from Mali (5+ yrs with "
        f"KoboToolbox/ODK for NGOs). I admire {company_name}'s remote, "
        f"data-driven work. Would love to connect."
    )[:280]   # hard cap so we always respect LinkedIn's limit
    return {"connection_note": connection_note, ...}
```

And here's a real connection note it generated for me (147 characters):

> Hi! I'm Kalifa, a data analyst from Mali (5+ yrs with KoboToolbox/ODK for NGOs). I admire Welthungerhilfe's remote, data-driven work. Would love to connect.

It's not magic prose. But it's *me*, personalized per company, in seconds, ready to send. Multiply that by five companies a day for 100 days, and you understand why I built this.

## The Moment That Changed How I See AI Agents

I want to tell you about one good moment and one bad one, because both taught me something.

**The surprise that gave me hope:** I never wrote a loop telling the agent "do this for each of the five companies." I just described the goal and gave it the tools. On its own, Hermes worked out that scoring → writing → saving had to *repeat per company*, and that the report should run only once, at the very end. Watching it sequence that without my instruction was the moment "agent" stopped being a buzzword for me. It was planning.

**The failure that humbled me:** in an early version, the agent confidently tried to call a tool named `find_jobs`. That tool does not exist. I never wrote it. The model simply *hallucinated* a plausible-sounding name, and my program crashed with a `KeyError`.

For a minute I felt that familiar discouragement - the "maybe this isn't for me" feeling. Then I realized the fix wasn't to fight the model, but to *expect* its mistakes. Instead of crashing, I made the dispatcher hand back a polite error listing the tools that actually exist:

```python
def call_tool(name, arguments):
    fn = tools.TOOL_REGISTRY.get(name)
    if fn is None:                       # Hermes sometimes invents a tool name
        return {"error": f"Unknown tool '{name}'. "
                         f"Available: {list(tools.TOOL_REGISTRY)}"}
    return fn(**arguments)
```

On the next step, the agent read that error, corrected itself, and called the real tool. That recovery taught me the most important lesson of this whole project: **agents are not flawless reasoners - they are imperfect collaborators, and your job is to design for their mistakes.**

## What Hermes Agent Is (And Isn't) Good At

Honest scorecard after two days of real use:

| What works well         | What needs work           |
|-------------------------|---------------------------|
| Multi-step planning     | Hallucinating tool names  |
| Tool chaining           | Long context management   |
| Local execution         | Speed on low-end hardware |
| Zero API cost           | Setup complexity          |

None of the "needs work" items stopped me. They just shaped how I built. Lower the temperature for steadier planning. Keep tool outputs small so context doesn't bloat. Handle invented tool names gracefully. Be patient on the first slow load. With those four habits, a 7B-class open model on a modest laptop did real, useful work.

## The Bigger Picture: Why This Matters Beyond Job Hunting

Here's the part I most want you to hear.

The job-hunting agent is almost beside the point. What actually moved me was the realization that I built a working AI agent **without paying anyone, without a fast machine, and without a stable connection**. The intelligence I used lives on my own disk.

For a lot of the world, that's not a convenience - it's the difference between participating and being locked out. A recurring $20/month API bill is trivial in some places and a real obstacle in others. Always-on internet is assumed in some places and a daily gamble in others. Open-weight agents like Hermes quietly remove both barriers. From Bamako. From Lagos. From Dhaka. From anywhere the default tools were never built with you in mind.

Remote work is supposed to mean talent can come from anywhere. AI is supposed to be a great equalizer. Both of those promises only come true if the tools are *accessible* - and accessible means local, free, and modest-hardware-friendly. That's what open source makes possible. It's not only a technical preference. It's about who gets to be in the room.

## Try It Yourself

You can run this today, wherever you are:

1. Install Ollama, then `ollama pull hermes3` and `ollama serve`.
2. `pip install openai`, then grab the two files (`tools.py`, `main.py`) from the repo.
3. Run `python main.py "your sector" 1` and watch the agent plan and work.

Code: **[github.com/Kalifasenou/hermes_agentic_challenge](https://github.com/Kalifasenou/hermes_agentic_challenge)**

If you build your own version - for a different sector, a different country, a different goal - tell me in the comments. I genuinely want to see what you make, especially if you're building it from somewhere the odds feel stacked against you. They're more buildable than they look.

## About The Author

I'm Kalifa Senou, a data analyst and Python developer from Mali - Bamako and Nioro du Sahel. I build data-collection systems for NGOs, and right now I'm building, in public, the tools to work remotely with the rest of the world. My English isn't perfect and my laptop isn't fast. I'm shipping anyway.
