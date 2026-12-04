import asyncio
import requests
from dotenv import load_dotenv

from google.adk.agents import Agent, ParallelAgent, SequentialAgent
from google.adk.runners import InMemoryRunner
from google.adk.tools import google_search

load_dotenv()


def get_weather(latitude: float, longitude: float) -> dict:
    """Fetches the current weather for a given latitude and longitude.

    Args:
        latitude: Latitude coordinate of the location (e.g. 41.9028 for Rome).
        longitude: Longitude coordinate of the location (e.g. 12.4964 for Rome).

    Returns:
        dict containing current weather data or an error message.
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current_weather": True,
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


# 1. Specialist Agents (run concurrently)
weather_agent = Agent(
    name="weather_agent",
    model="gemini-3.8-flash",
    description="Fetches current weather for a destination.",
    instruction="""
        You are a weather specialist.
        Identify the destination from the user request, determine its latitude and longitude,
        and call get_weather to retrieve current weather conditions.
    """,
    tools=[get_weather],
    output_key="weather_info",
)

venue_agent = Agent(
    name="venue_agent",
    model="gemini-3.8-flash",
    description="Finds venue options and top attractions for a destination.",
    instruction="""
        You are a sightseeing and venue specialist.
        Search for top attractions, venues, and sightseeing highlights for the specified destination.
    """,
    tools=[google_search],
    output_key="venue_info",
)

hotel_agent = Agent(
    name="hotel_agent",
    model="gemini-3.8-flash",
    description="Finds top hotels for a destination.",
    instruction="""
        You are an accommodation specialist.
        Search for top hotels and lodging options for the specified destination.
    """,
    tools=[google_search],
    output_key="hotel_info",
)

# 2. Parallel Orchestrator: runs all three specialists concurrently
parallel_agent = ParallelAgent(
    name="parallel_info_gatherer",
    sub_agents=[weather_agent, venue_agent, hotel_agent],
    description="Gathers weather, venues, and hotel info in parallel.",
)

# 3. Summarizer Agent: synthesizes parallel outputs from state into a cohesive plan
summary_agent = Agent(
    name="trip_summary_agent",
    model="gemini-3.8-flash",
    description="Synthesizes all gathered information into a cohesive trip plan.",
    instruction="""
        You are the lead travel planner.
        Review the findings gathered by your specialist team:
        
        Weather:
        {weather_info}
        
        Sightseeing & Venues:
        {venue_info}
        
        Hotels:
        {hotel_info}
        
        Synthesize these details into a comprehensive, well-structured travel recommendation.
    """,
)

# 4. Root Pipeline: Parallel collection step -> Summarization step
root_agent = SequentialAgent(
    name="planner_pipeline",
    sub_agents=[parallel_agent, summary_agent],
    description="Gathers destination data in parallel and summarizes the trip plan.",
)


async def main():
    runner = InMemoryRunner(agent=root_agent)
    await runner.run_debug("""
        Plan a trip to Italy.
        What's the current weather in Rome?
        Also, find top sightseeing and hotels.
    """)


if __name__ == "__main__":
    asyncio.run(main())