import os
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.tavily import TavilyTools

from dotenv import load_dotenv

load_dotenv()

openai_api_key = os.getenv("OPENAI_API_KEY")
tavily_api_key = os.getenv("TAVILY_API_KEY")

if not openai_api_key:
    raise ValueError(
        "OPENAI_API_KEY not found in environment variables. Please check your .env file."
    )

if not tavily_api_key:
    raise ValueError(
        "TAVILY_API_KEY not found in environment variables. Please check your .env file."
    )

tavily_tools = TavilyTools(api_key=tavily_api_key)
model = OpenAIChat(id="gpt-4o", api_key=openai_api_key)

web_fetcher = Agent(
    name="WebFetcher",
    model=model,
    tools=[tavily_tools],
    description="Fetches real-time trending topics for trivia",
    instructions="""
    1. Search for trending topics in specified category
    2. Extract current facts and data
    3. Return structured information for question building
    """,
)
