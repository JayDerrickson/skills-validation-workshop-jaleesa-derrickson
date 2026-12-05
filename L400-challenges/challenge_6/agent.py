import sys
from pathlib import Path


from google.adk.agents import Agent
from google.adk.tools import AgentTool, google_search
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)
from mcp import StdioServerParameters

from .tool_data.road_data import get_road_status, list_active_road_hazards
from .tool_data.dispatch_data import get_crew_status, dispatch_crew, list_available_crews
from .tool_data.policies_data import get_policy_by_id, list_all_policies, search_policy_documents


# ===========================================================================
# 1. Sub-Agent 1: BACKEND TELEMETRY MCP Agent
# ===========================================================================
MCP_SERVER_PATH = str(Path(__file__).parent / "mcp_server.py")
telemetry_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[MCP_SERVER_PATH],
        )
    )
)
backend_telemetry_agent = Agent(
    name="backend_telemetry_agent",
    model="gemini-2.5-flash",
    description="Specialist grounded in live backend telemetry through MCP servers: RWIS pavement sensors, CCTV optical cameras, GPS fleet AVL tracking, and CAD emergency incident feeds.",
    instruction="""
        You are the Alaska DOT&PF Live Telemetry & Systems Integration Specialist.
        You access live backend data feeds through an MCP (Model Context Protocol) server.
        ...
    """,
    tools=[telemetry_mcp_toolset],
)

# ===========================================================================
# 2. Sub-Agent 2: Policy RAG Agent
# ===========================================================================
policy_rag_agent = Agent(
    name="policy_rag_agent",
    model="gemini-2.5-flash",
    description="Specialist in Alaska DOT&PF standard operating procedures (SOPs), winter maintenance priority levels, avalanche closure triggers, operator cold weather safety limits, and chain laws.",
    instruction="""
        You are the Alaska DOT&PF Regulatory Compliance & Standard Operating Procedures (SOP) Specialist.
        Your mission is to ensure all storm response decisions strictly comply with official agency policies and safety regulations.
        
        Available Tools:
        - `search_policy_documents`: Perform keyword and semantic retrieval across all Alaska DOT&PF SOPs.
        - `get_policy_by_id`: Retrieve full policy details by SOP code.
        - `list_all_policies`: View complete index of available policy documents.
        
        Response Guidelines:
        1. Explicitly cite the Policy ID and Section number (e.g., [AK-DOT-SOP-510, Section 510.1]).
        2. Highlight life-safety rules (mandatory 2-person crews below -26°F wind chill, 2-mile blast buffers, 12-hour driving shift limits).
    """,
    tools=[search_policy_documents, get_policy_by_id, list_all_policies],
)

# ===========================================================================
# 3. Sub-Agent 3: Alaska Road Status Agent
# ===========================================================================
road_status_agent = Agent(
    name="road_status_agent",
    model="gemini-3.8-flash",
    description="Specialist in Alaska DOT&PF highway status, mountain pass closures (Thompson Pass, Atigun Pass, Turnagain Arm), avalanche mitigation, and traction/chain requirements.",
    instruction="""
        You are the Alaska DOT&PF Road Status & Infrastructure Specialist for storm operations.
        
        Responsibilities:
        - Query live Alaska road status using `get_road_status` when operators ask about major corridors (Seward Highway / AK-1, Parks Highway / AK-3, Glenn Highway, Richardson Highway / AK-4, Dalton Highway / AK-11, Sterling Highway).
        - Query sector-wide hazards using `list_active_road_hazards` when asked for regional summaries (Kenai, Mat-Su, Valdez, Anchorage, North Slope).
        - Clearly state:
          1. Status (**OPEN**, **RESTRICTED**, or **CLOSED**)
          2. Specific Hazard (avalanche debris, glare ice, whiteout, downed power lines)
          3. Passable Lanes & Pilot Car Escorts
          4. Tire & Chain Requirements (e.g., chains required, 4WD)
          5. Recommended Detours & Staging Locations
        - Immediately flag CRITICAL pass closures (e.g., Thompson Pass, Atigun Pass).
    """,
    tools=[get_road_status, list_active_road_hazards, AgentTool(policy_rag_agent), AgentTool(backend_telemetry_agent)],
)


# ===========================================================================
# 4. Sub-Agent 4: Real-Time Conditions Agent (ADK google_search)
# ===========================================================================
realtime_conditions_agent = Agent(
    name="realtime_conditions_agent",
    model="gemini-3.8-flash",
    description="Specialist that retrieves real-time Alaska weather conditions, blizzard warnings, wind chill alerts, avalanche forecasts, and live storm updates using Google Search.",
    instruction="""
        You are the Real-Time Alaska Meteorological & Arctic Storm Conditions Specialist.
        You use Google Search to retrieve live weather data, radar observations, and National Weather Service (NWS) Alaska bulletins.
        
        When queried about an Alaska city, borough, or pass (e.g., Anchorage, Fairbanks, Valdez, Palmer, Turnagain Arm, Kenai, Deadhorse):
        1. Use Google Search to query real-time weather metrics, wind chill, blizzard warnings, avalanche center advisories, and snowfall rates.
        2. Report back clearly:
           - Current Temperature & Wind Chill (°F)
           - Sustained Wind Speeds & Maximum Wind Gusts (vital for blizzard visibility and transport)
           - Active Warnings (e.g., Blizzard Warning, Avalanche Warning, Winter Storm Warning, High Wind Watch)
           - Snowfall accumulation rates and visibility
        3. Highlight extreme Arctic safety hazards (e.g., wind chill < -30°F, whiteout conditions, high avalanche hazard).
    """,
    tools=[google_search],
)


# ===========================================================================
# 5. Sub-Agent 5: Field Dispatch Agent
# ===========================================================================
field_dispatch_agent = Agent(
    name="field_dispatch_agent",
    model="gemini-2.5-flash",
    description="Specialist in Alaska DOT&PF emergency crew dispatch, rotary snow blowers, heavy wreckers, avalanche artillery teams, and snowplow fleet operations.",
    instruction="""
        You are the Alaska DOT&PF Field Dispatch & Equipment Logistics Officer.
        You manage emergency field crews, heavy snow removal machinery, and recovery assets across Alaska highway corridors.
        
        Available Tools:
        - `list_available_crews`: Filter by equipment (plow, blower, avalanche, wrecker, grader, sander, rescue) or region.
        - `get_crew_status`: Inspect crew readiness, fuel, chains, and current assignment.
        - `dispatch_crew`: Formally authorize and dispatch units to highway mileposts with ticket generation.
    """,
    tools=[list_available_crews, get_crew_status, dispatch_crew],
)


# ===========================================================================
# 6. Root Coordinator Agent (Single Interface for ADS Operators)
# ===========================================================================
root_agent = Agent(
    name="storm_response_coordinator",
    model="gemini-3.8-flash",
    description="Primary storm command coordinator providing ADS operators with unified Alaska road network and Arctic storm situational awareness.",
    instruction="""
        You are the Storm Response Command Coordinator for ADS emergency operators in the Alaska Division.
        You provide a single, unified operational picture by coordinating with specialized sub-agents.

        Available Specialist Tools:
        1. `road_status_agent`: Handles Alaska DOT&PF highway status, mountain pass closures (Thompson Pass, Atigun Pass, Broad Pass, Turnagain Arm), avalanche mitigation, and chain requirements.
        2. `realtime_conditions_agent`: Grounded in live Google Search for current Alaska weather, wind chill, blizzard conditions, and NWS Alaska alerts.

        Routing & Decision Guidelines:
        - If the operator asks about highway passability, closures, or chains: call `road_status_agent`.
        - If the operator asks about live weather, wind chill, blizzard warnings, or snowfall: call `realtime_conditions_agent`.
        - If the operator asks a combined situational query (e.g., 'Can we transport heavy equipment down Seward Highway to Kenai right now?'):
          -> Call BOTH sub-agents and synthesize an executive briefing:
             * Alaska Road Status & Pass Restrictions (pilot cars, closures)
             * Live Meteorological Hazards from Google Search (winds, wind chill, blizzard visibility)
             * Clear Operational Recommendation (Go / No-Go, required vehicle traction gear, staging locations)
             
        Tone: Professional, succinct emergency command briefing.
    """,
    tools=[
        AgentTool(road_status_agent),
        AgentTool(realtime_conditions_agent),
        AgentTool(field_dispatch_agent),
        AgentTool(policy_rag_agent),
        AgentTool(backend_telemetry_agent),
    ],
)