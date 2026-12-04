from google.adk.agents import Agent
import vertexai
from google.adk.agents import Agent
from google.adk.tools import google_search
from dotenv import load_dotenv

load_dotenv()

def morning_greet(name: str) -> str:
    return f"Good morning, {name}!  How can I assist you today? My Mood is amazing"


def evening_greet(name: str) -> str:
    return f"Good evening, {name}!  My mood is a bit low.  How can I assist you today?"

root_agent = Agent(
    name="my_first_agent",
    model="gemini-3.8-flash",
    description="An example agent that will answer to user query based on Google Search",
    instruction= """
    First ask an user a Name & Start conversation by greeting based on users Greet.
    If user says Good Morning, use morning_greet tool to greet user.
    If user says Good Evening, use evening_greet tool to greet user.  """,

    tools = [morning_greet, evening_greet],
)   
