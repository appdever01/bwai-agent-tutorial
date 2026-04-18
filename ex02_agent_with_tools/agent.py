"""
Example 2 — Agent with Tools
Give the agent real capabilities by handing it Python functions.

Key concepts:
  - Any Python function can be a tool — just pass it in `tools=[...]`
  - The function's docstring IS the tool description the LLM reads
  - Type hints tell the LLM what arguments look like
  - Return a dict so the agent can reason over structured results
  - The LLM decides WHEN to call the tool based on the user's message
"""

import random
from datetime import datetime

from google.adk.agents import Agent


def get_weather(city: str) -> dict:
    """Get the current weather for a given city.

    Args:
        city: The name of the city, e.g. "Tokyo" or "New York".

    Returns:
        A dict with `status`, `temperature_c`, `condition`, and `city`.
    """
    fake_conditions = ["sunny", "cloudy", "rainy", "snowy", "windy"]
    return {
        "status": "success",
        "city": city,
        "temperature_c": random.randint(-5, 35),
        "condition": random.choice(fake_conditions),
    }


def get_current_time(timezone: str = "UTC") -> dict:
    """Return the current date and time for a timezone label.

    Args:
        timezone: A timezone label like "UTC", "PST", "JST". Stored as-is.

    Returns:
        A dict with `status`, `timezone`, and an ISO `datetime` string.
    """
    return {
        "status": "success",
        "timezone": timezone,
        "datetime": datetime.utcnow().isoformat() + "Z",
    }


def roll_dice(sides: int = 6, count: int = 1) -> dict:
    """Roll one or more dice and return the results.

    Args:
        sides: Number of sides per die (default 6).
        count: How many dice to roll (default 1).
    """
    rolls = [random.randint(1, sides) for _ in range(count)]
    return {"status": "success", "rolls": rolls, "total": sum(rolls)}


root_agent = Agent(
    name="concierge",
    model="gemini-2.5-flash-lite",
    description="A helpful concierge that can check weather, time, and roll dice.",
    instruction=(
        "You are a concierge agent. Use your tools to answer questions precisely. "
        "If the user asks for weather, time, or a dice roll, call the matching tool — "
        "never make up values. After calling a tool, summarize the result in one sentence."
    ),
    tools=[get_weather, get_current_time, roll_dice],
)
