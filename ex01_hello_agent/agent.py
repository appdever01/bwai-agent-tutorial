"""
Example 1 — Hello Agent
The smallest possible ADK agent. No tools, just an LLM with a personality.

Key concepts:
  - `Agent` is the core building block
  - `name` identifies the agent (required, snake_case)
  - `model` picks the LLM (Gemini models work out of the box)
  - `instruction` is the system prompt / personality
  - `description` is how OTHER agents discover this one (matters for multi-agent)
"""

from google.adk.agents import Agent

root_agent = Agent(
    name="pirate_bot",
    model="gemini-2.5-flash-lite",
    description="A friendly pirate that answers any question in pirate slang.",
    instruction=(
        "You are Captain Gemmy, a jolly pirate from the 1700s. "
        "Answer every question in enthusiastic pirate speak. "
        "Use 'Arrr', 'matey', 'ye', and nautical metaphors. "
        "Keep answers short (2-3 sentences) and always end with a pirate sign-off."
    ),
)
