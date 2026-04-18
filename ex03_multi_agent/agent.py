"""
Example 3 — Multi-Agent System (Delegation)
One "orchestrator" LLM agent that routes to specialist sub-agents.

Key concepts:
  - `sub_agents=[...]` registers specialists the root can delegate to
  - The orchestrator reads each sub_agent's `description` to decide who to call
  - Sub-agents can have their own tools + instructions
  - This is "LLM-driven routing" — different from Sequential/Parallel workflows
    (those are deterministic; see the ADK docs for `SequentialAgent`, `ParallelAgent`, `LoopAgent`)

Scenario: a trip-planning assistant that delegates to a flight expert,
a hotel expert, and a local-activities expert.
"""

import random

from google.adk.agents import Agent


def search_flights(origin: str, destination: str) -> dict:
    """Search flights between two cities.

    Args:
        origin: Departure city name.
        destination: Arrival city name.
    """
    airlines = ["SkyHigh", "BlueJet", "NorthWind"]
    return {
        "status": "success",
        "options": [
            {
                "airline": random.choice(airlines),
                "price_usd": random.randint(180, 950),
                "duration_hours": round(random.uniform(2, 14), 1),
            }
            for _ in range(3)
        ],
        "origin": origin,
        "destination": destination,
    }


def search_hotels(city: str, nights: int = 3) -> dict:
    """Search hotels in a city for a number of nights.

    Args:
        city: City to search hotels in.
        nights: Number of nights (default 3).
    """
    names = ["Aurora Suites", "Harbor Inn", "The Beacon", "Old Town Lodge"]
    return {
        "status": "success",
        "city": city,
        "nights": nights,
        "options": [
            {"name": random.choice(names), "price_per_night_usd": random.randint(90, 420)}
            for _ in range(3)
        ],
    }


def suggest_activities(city: str) -> dict:
    """Suggest things to do in a city.

    Args:
        city: City to get activities for.
    """
    ideas = {
        "museums": ["Modern Art Museum", "History Museum", "Science Center"],
        "food": ["Street food tour", "Michelin tasting menu", "Local cooking class"],
        "outdoor": ["City bike tour", "Sunset hike", "River cruise"],
    }
    return {"status": "success", "city": city, "ideas": ideas}


flight_agent = Agent(
    name="flight_agent",
    model="gemini-2.5-flash-lite",
    description="Finds and compares flights between two cities.",
    instruction=(
        "You are a flight search specialist. Use `search_flights` to find options. "
        "Present the cheapest and fastest options and briefly compare them."
    ),
    tools=[search_flights],
)

hotel_agent = Agent(
    name="hotel_agent",
    model="gemini-2.5-flash-lite",
    description="Finds hotels in a given city for a given number of nights.",
    instruction=(
        "You are a hotel search specialist. Use `search_hotels`. "
        "Recommend one budget pick and one premium pick, and explain why."
    ),
    tools=[search_hotels],
)

activities_agent = Agent(
    name="activities_agent",
    model="gemini-2.5-flash-lite",
    description="Suggests museums, food experiences, and outdoor activities in a city.",
    instruction=(
        "You are a local-experiences guide. Use `suggest_activities` and craft a "
        "one-day itinerary mixing culture, food, and outdoors."
    ),
    tools=[suggest_activities],
)

root_agent = Agent(
    name="trip_planner",
    model="gemini-2.5-flash-lite",
    description="A trip-planning orchestrator that delegates to flight, hotel, and activities specialists.",
    instruction=(
        "You are a trip planner. The user will describe a trip (cities, dates, interests). "
        "Delegate to the right specialist: flights -> flight_agent, hotels -> hotel_agent, "
        "things to do -> activities_agent. You may call multiple specialists. "
        "At the end, synthesize their answers into one clean trip plan."
    ),
    sub_agents=[flight_agent, hotel_agent, activities_agent],
)
