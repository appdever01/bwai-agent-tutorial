# Google ADK — Tutorial from Zero to Crew

A hands-on path for learning [Google's Agent Development Kit](https://github.com/google/adk-python) (ADK). Four examples, each introduces ONE new concept. You can teach this in ~45 minutes.

---

## Mental model (teach this first)

> **An ADK agent = an LLM + a personality + optional tools + optional sub-agents.**

That's it. Everything else is composition.

The three building blocks you'll combine:

| Piece | What it is | Example |
|---|---|---|
| **`Agent`** | An LLM with an `instruction` (system prompt), a `model`, and a `name`. | A pirate chatbot. |
| **Tools** | Plain Python functions the LLM can call. The docstring IS the spec. | `get_weather(city)`. |
| **Sub-agents** | Other agents this one can delegate to or run in sequence. | Trip planner → flight/hotel/activities experts. |

Two ways to compose multiple agents:

1. **LLM routing** — `sub_agents=[...]` on a regular `Agent`. The orchestrator LLM reads each child's `description` and picks who to call. Flexible, non-deterministic.
2. **Workflow agents** — `SequentialAgent`, `ParallelAgent`, `LoopAgent`. Deterministic pipelines. Good when order matters.

---

## Setup (do this once)

```bash
cd ~/adk-tutorial
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and paste your Google AI Studio API key
# Grab one at: https://aistudio.google.com/apikey
```

Copy your `.env` into each example folder (ADK loads `.env` from the agent's folder):

```bash
for d in 0*/; do cp .env "$d"; done
```

### Run any example with the dev UI

```bash
adk web
# open http://localhost:8000 — pick an agent from the dropdown, chat with it
```

Or in the terminal:

```bash
adk run 01_hello_agent
```

---

## The four examples

### 1. `01_hello_agent` — the smallest possible agent
**Teaches:** `Agent`, `name`, `model`, `instruction`, `description`.

A pirate that answers anything in pirate slang. No tools. This is the "Hello World" — prove the setup works and that you understand what each field does.

**Try:** *"What is quantum entanglement?"* → expect an Arrr-heavy explanation.

---

### 2. `02_agent_with_tools` — give the agent real capabilities
**Teaches:** tools as plain Python functions, type hints, structured return values.

A concierge with three tools: `get_weather`, `get_current_time`, `roll_dice`. The model decides when to call each.

**Key insight to teach:** the LLM reads the function's **docstring and type hints** as the tool spec. Good docstrings = reliable tool calls. Always return a `dict` with a `status` field so the agent can reason about failures.

**Try:** *"Roll 3 twenty-sided dice then tell me the weather in Reykjavík."* → watch it call two tools in one turn.

---

### 3. `03_multi_agent` — delegation between agents
**Teaches:** `sub_agents`, LLM-driven routing, specialization.

A trip planner with three specialists underneath (flights, hotels, activities). The root agent reads each child's `description` to decide who to call.

**Key insight to teach:** `description` is for *other agents*, `instruction` is for *the LLM itself*. Get the descriptions right or routing breaks.

**Try:** *"Plan a 4-night trip from Tokyo to Lisbon — flights, hotel, and things to do."* → it should delegate to all three.

---

### 4. `04_research_crew` — deterministic pipeline (the cool one)
**Teaches:** `SequentialAgent`, `output_key`, `{state}` templating, built-in `google_search` tool.

A three-stage content pipeline:

```
Researcher (google_search)  →  Writer  →  Editor
  output_key="research_notes"   output_key="draft"   output_key="final_article"
```

Each stage writes to session state under its `output_key`. The next stage reads it via `{research_notes}` / `{draft}` templating in its instruction. This is the same pattern CrewAI/LangGraph call a "pipeline."

**Try:** *"Write me an article about octopus intelligence."* → watch it research → draft → polish, all automatically.

---

## Teaching order (suggested script)

1. **Start with the mental model** (the table above). 2 minutes.
2. **Run Example 1 live.** Change the `instruction` from pirate to 1920s gangster. Re-run. Drives home that the instruction IS the personality.
3. **Run Example 2.** Point out: "I didn't register these tools anywhere special — I just put the function in `tools=[...]`. ADK reads the docstring."
4. **Run Example 3.** Ask: *"What if the specialist `description` was blank?"* (Answer: the orchestrator won't know who to call.)
5. **Run Example 4.** This is the wow moment — a 50-line file produces a finished article. Show how `output_key` + `{state}` templating chains them.

---

## Common gotchas

- **Agent names must be valid Python identifiers.** `name="trip-planner"` will fail; use `trip_planner`.
- **`.env` must be in the agent's folder** (not just the root). The `adk` CLI loads it from there.
- **Tool docstrings matter.** A vague docstring = the LLM won't call the tool at the right time. Write them like API docs.
- **Avoid `Optional[...]` / union types in tool signatures.** Stick to concrete types (`str`, `int`, `dict`) — the schema extractor is stricter than you'd expect.
- **Model name.** `gemini-2.0-flash` is a good default for learning. For production reasoning, try `gemini-2.5-pro`.

---

## What to learn next

- **`LoopAgent`** — run sub-agents in a loop until a condition is met (great for critique-and-revise).
- **`ParallelAgent`** — fan out, gather results (great for multi-source research).
- **Session / Memory services** — persist conversation state across runs.
- **Custom tools with `FunctionTool`** — more control over tool schema and auth.
- **Deploying to Vertex AI Agent Engine** — when you're ready to ship.

Docs: <https://google.github.io/adk-docs/>
Source: <https://github.com/google/adk-python>
