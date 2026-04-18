"""
Example 4 — Research Crew (Sequential Workflow, the cool one)
A deterministic pipeline: Researcher -> Writer -> Editor.

Key concepts:
  - `SequentialAgent` runs sub-agents in a FIXED order, one after another
  - `output_key` on an agent saves its response into session.state
  - Downstream agents read prior output via `{state_var}` templating in their instruction
  - This is how you build repeatable pipelines (vs. LLM-driven delegation in Example 3)

Scenario: give it a topic. The crew researches it, drafts a short article,
then polishes the final version.
"""

from google.adk.agents import Agent, SequentialAgent
from google.adk.tools import google_search


researcher = Agent(
    name="researcher",
    model="gemini-2.5-flash-lite",
    description="Gathers 4-6 key facts about a topic using web search.",
    instruction=(
        "You are a research assistant. The user will give you a topic. "
        "Use `google_search` to find 4-6 interesting, factual, recent points about it. "
        "Output a clean bulleted list. No fluff, no opinion."
    ),
    tools=[google_search],
    output_key="research_notes",
)

writer = Agent(
    name="writer",
    model="gemini-2.5-flash-lite",
    description="Turns research bullets into a ~200-word engaging article draft.",
    instruction=(
        "You are a science/tech writer. Here are research notes:\n\n"
        "{research_notes}\n\n"
        "Write a punchy 200-word article for a curious general audience. "
        "Hook in the first sentence. No headings. No lists."
    ),
    output_key="draft",
)

editor = Agent(
    name="editor",
    model="gemini-2.5-flash-lite",
    description="Polishes a draft for clarity, flow, and tone.",
    instruction=(
        "You are a senior editor. Here is a draft:\n\n"
        "{draft}\n\n"
        "Return the FINAL version only. Tighten wording, fix awkward phrasing, "
        "keep it ~200 words, and add one memorable closing line."
    ),
    output_key="final_article",
)

root_agent = SequentialAgent(
    name="research_crew",
    description="Researches a topic, drafts an article, and polishes it.",
    sub_agents=[researcher, writer, editor],
)
