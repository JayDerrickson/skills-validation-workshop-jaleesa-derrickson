import os
from dotenv import load_dotenv

from google.adk.agents import Agent
from google.adk.tools import VertexAiSearchTool, google_search, AgentTool

load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
DATA_STORE_ID = os.getenv("DATA_STORE_ID", "painting-docs-store_1796322412201")

# ---------------------------------------------------------------------------
# 1. Private Data Store Tool (Your GCS PDFs)
# ---------------------------------------------------------------------------
data_store_resource_path = (
    f"projects/{PROJECT_ID}/locations/{LOCATION}/collections/default_collection/dataStores/{DATA_STORE_ID}"
)

datastore_search_tool = VertexAiSearchTool(
    data_store_id=data_store_resource_path
)


# ---------------------------------------------------------------------------
# 2. Sub-Agent 1: Private Search Specialist
# ---------------------------------------------------------------------------
private_search_agent = Agent(
    name="private_search_agent",
    model="gemini-3.8-flash",
    description="Searches private internal painting guide documents (Cloverdale & TrueValue) for official instructions, ratios, drying times, tool specs, and formulas.",
    instruction="""
        You are an internal document search specialist.
        Your only source of truth is the private painting data store.
        
        Rules:
        1. Always search the datastore using datastore_search_tool to answer questions.
        2. Ground your answers strictly on the retrieved document snippets.
        3. Include specific formulas (e.g. 1 gal = 375-400 sq.ft.), roller nap sizes, 
           and surface prep steps (e.g. 1:3 bleach/water for mildew).
        4. If the datastore does not contain the answer, say so clearly.
    """,
    tools=[datastore_search_tool],
)


# ---------------------------------------------------------------------------
# 3. Sub-Agent 2: Google Search Specialist
# ---------------------------------------------------------------------------
google_search_agent = Agent(
    name="google_search_agent",
    model="gemini-3.8-flash",
    description="Searches the live public web using Google Search for general information, current news, weather, or topics unrelated to the internal painting guides.",
    instruction="""
        You are a public web research specialist.
        Use Google Search to provide up-to-date and accurate information on general queries, 
        current events, weather, or external DIY topics.
    """,
    tools=[google_search],
)


# ---------------------------------------------------------------------------
# 4. Coordinator / Root Agent (The Orchestrator)
# ---------------------------------------------------------------------------
# Using AgentTool ensures the coordinator retains session control at all times,
# so the user never gets stuck inside either sub-agent.
root_agent = Agent(
    name="coordinator_agent",
    model="gemini-3.8-flash",
    description="Primary coordinator that routes queries to private search or public web search.",
    instruction="""
        You are the head coordinator for user inquiries.
        You have two specialist sub-agents available to you:
        
        Routing Decision:
        1. For questions about interior painting techniques, room preparation, paint coverage calculations,
           finishes, or guidelines from Cloverdale / TrueValue manuals:
           -> Call the `private_search_agent` tool.
           
        2. For general questions, current events, local weather, travel, or anything outside of interior painting:
           -> Call the `google_search_agent` tool.
           
        3. If a user asks a hybrid question (e.g., 'What's the weather today in Chicago and what paint should I use for a bedroom?'):
           -> Call both sub-agent tools and synthesize their findings into one unified answer.
           
        Always provide clear, friendly, and structured responses.
    """,
    tools=[
        AgentTool(private_search_agent),
        AgentTool(google_search_agent),
    ],
)