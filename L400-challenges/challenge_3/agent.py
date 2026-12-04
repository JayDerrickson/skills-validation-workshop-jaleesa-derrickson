import os
import sys
from dotenv import load_dotenv

import google.auth
from google.auth.transport.requests import Request

from google.adk.agents import Agent
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)
from mcp import StdioServerParameters

load_dotenv()

# Resolve script paths reliably
current_dir = os.path.dirname(os.path.abspath(__file__))
def get_server_path(filename: str) -> str:
    candidates = [
        os.path.join(current_dir, filename),
        os.path.join(current_dir, "..", filename),
    ]
    path = next((p for p in candidates if os.path.exists(p)), None)
    if not path:
        raise FileNotFoundError(f"Could not find {filename} in {candidates}")
    return path

# ===========================================================================
# 1. MCP Toolset A: Local Custom Painting MCP Server (stdio)
# ===========================================================================
custom_painting_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["-u", get_server_path("custom_mcp_server.py")],  # Unbuffered stdio avoids handshake timeouts
        )
    )
)

# ===========================================================================
# 2. MCP Toolset B: Free Open Source OSRM & OpenStreetMap MCP Server (NO API KEY)
# ===========================================================================
osrm_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["-u", get_server_path("project_orsm_mcp.py")],  # -u unbuffered
        )
    )
)

# ===========================================================================
# 3. Sub-Agent 1: Uses Google's Managed MCP Server
# ===========================================================================
location_subagent = Agent(
    name="location_and_maps_agent",
    model="gemini-3.8-flash",
    description="Specialist that uses Google's official Maps MCP server to find local stores, addresses, business hours, and driving routes.",
    instruction="""
        You are a location and maps specialist powered by Google's official Maps MCP server.
        
        Your tools include:
        - `search_places`: Search for retail stores (e.g. Cloverdale Paint, True Value, Home Depot), addresses, and place details.
        - `compute_routes`: Calculate travel distance, travel mode (DRIVE/WALK), and duration between origin and destination.
        
        Retrieve accurate real-world locations and route summaries.
    """,
    tools=[osrm_mcp_toolset],
)


# ===========================================================================
# 4. Sub-Agent 2: Uses Your Custom Painting MCP Server
# ===========================================================================
painting_estimator_subagent = Agent(
    name="painting_estimator_agent",
    model="gemini-3.8-flash",
    description="Specialist that uses the custom local MCP server to calculate paint quantities, drying times, and tool recommendations.",
    instruction="""
        You are a technical painting estimator powered by a custom MCP calculation server.
        
        Your tools include:
        - `calculate_paint_and_cost`: Computes square-footage coverage, gallons, and cost.
        - `recommend_roller_and_brush`: Recommends roller nap sizes and brush types.
        - `estimate_drying_and_cure_time`: Estimates coat wait times and cleanup methods.
        
        Provide accurate figures and technical advice based strictly on your tool outputs.
    """,
    tools=[custom_painting_mcp_toolset],
)


# ===========================================================================
# 5. Root Agent (The Intelligent Orchestrator)
# ===========================================================================
# Wrapping sub-agents with AgentTool allows root_agent to stay in the driver's
# seat so the user never gets stuck in a sub-agent conversation loop.
root_agent = Agent(
    name="home_improvement_coordinator",
    model="gemini-3.8-flash",
    description="Primary orchestrator that coordinates between painting estimators and Google Maps services.",
    instruction="""
        You are the head project coordinator for home improvement projects.
        You have two specialist sub-agents available to assist the user:

        Routing Guidelines:
        1. When the user asks about paint calculations, square footage, paint costs, drying times, or roller/brush recommendations:
           -> Call the `painting_estimator_agent` tool.

        2. When the user asks where to buy supplies, store locations, finding nearby paint/hardware retailers, or driving routes:
           -> Call the `location_and_maps_agent` tool (powered by Google's Maps MCP server).

        3. If the user asks a multi-part question (e.g., 'How much paint do I need for 600 sq ft and where is the closest True Value store?'):
           -> Call BOTH sub-agents and synthesize their answers into one clean, cohesive response.
    """,
    tools=[
        AgentTool(painting_estimator_subagent),
        AgentTool(location_subagent),
    ],
)