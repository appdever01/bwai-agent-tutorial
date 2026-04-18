"""
Example 5 — Programmatic (no adk web)

Same Agent shape as the other examples, but this module is also used by
`run_cli.py` and `server.py` to drive the agent from your own Python code.

Key concepts:
  - An Agent is just a Python object. `adk web` is only one way to run it.
  - In your own app you import `root_agent` and drive it with a Runner.
"""

from google.adk.agents import Agent


root_agent = Agent(
    name="programmatic_assistant",
    model="gemini-2.5-flash-lite",
    description="A concise assistant driven from Python code, not the ADK web UI.",
    instruction=(
        "You are a concise, helpful assistant. "
        "Keep answers short (1-3 sentences) unless asked for detail."
    ),
)
