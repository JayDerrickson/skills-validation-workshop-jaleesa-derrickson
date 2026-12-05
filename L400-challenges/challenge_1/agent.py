import asyncio
import requests
from dotenv import load_dotenv

from google.adk.agents import Agent, ParallelAgent, SequentialAgent
from google.adk.tools import google_search, AgentTool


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
    model="gemini-2.5-flash",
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
    model="gemini-2.5-flash",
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
    model="gemini-2.5-flash",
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

# 3. Draft Agent: synthesizes parallel outputs from state into a cohesive draft plan
draft_agent = Agent(
    name="trip_draft_agent",
    model="gemini-2.5-flash",
    description="Synthesizes all gathered information into a cohesive trip draft plan.",
    instruction="""
        You are the lead travel planner.
        Review the findings gathered by your specialist team:
        
        Weather:{weather_info}
        Sightseeing & Venues:{venue_info}
        Hotels:{hotel_info}
        
        Synthesize these details into an initial draft travel recommendation.
    """,
    output_key="draft_plan"
)


# 4. Validate Agent: Validates the draft plan
validation_agent = Agent(
    name="validation_agent",
    model="gemini-2.5-flash",
    description="Validates the draft plan for feasibility, completeness, and logical flow.",
    instruction="""
        You are a Quality & Feasibility Validator.
        Carefully inspect the draft travel plan:
        {draft_plan}
        Validate the plan against these criteria:
        1. Are the hotel and venue recommendations logically located near each other?
        2. Are weather considerations appropriately factored into outdoor activities?
        3. Are there clear timing recommendations or missing practical details?
        Provide a structured critique listing:
        - Passed Checks
        - Missing or Inconsistent Elements
        - Concrete recommendations for improvement
    """,
    output_key="validation_feedback",
)

# 5. Refine Agent: Refines the finalized trip plan
refinement_agent = Agent(
    name="refinement_agent",
    model="gemini-2.5-flash",
    description="Refines and finalizes the travel plan incorporating validation feedback.",
    instruction="""
        You are the Senior Executive Travel Editor.
        Review the initial draft:
        {draft_plan}
        And review the quality validation critique:
        {validation_feedback}
        Refine, polish, and produce the final, high-quality itinerary addressing all critiques.
    """,
    output_key="final_plan",
)

trip_planning_workflow = SequentialAgent(
    name="trip_planning_workflow",
    sub_agents=[parallel_agent, draft_agent, validation_agent, refinement_agent],
    description="Executes the full research, drafting, validation, and refinement workflow for a trip destination.",
)


# 4. Root Pipeline: Research -> Draft -> Validate -> Refine
root_agent = Agent(
    name="trip_planner_agent",
    model="gemini-2.5-flash",
    description="Main conversational assistant that interacts with the user.",
    instruction="""
        You are the Lead Travel Concierge.
        
        - If the user simply says hello, greets you, or gives an incomplete question:
          Greet them warmly, introduce what you can do, and ask where they would like to travel.
          DO NOT call the `trip_planning_workflow` tool for simple greetings.
          
        - When the user asks to plan a trip or research a destination:
          Call the `trip_planning_workflow` tool to run the multi-agent research and refinement pipeline.
          
        - After receiving the final refined plan:
          Present it clearly to the user, and explicitly ask:
          "Is this response adequate for your trip, or would you like me to adjust any details?"
    """,
    tools=[AgentTool(trip_planning_workflow)],
)