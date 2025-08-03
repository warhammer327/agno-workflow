import os
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from dotenv import load_dotenv

load_dotenv()

openai_api_key = os.getenv("OPENAI_API_KEY")

if not openai_api_key:
    raise ValueError(
        "OPENAI_API_KEY not found in environment variables. Please check your .env file."
    )

model = OpenAIChat(id="gpt-4o", api_key=openai_api_key)

game_master = Agent(
    name="GameMaster",
    model=model,
    description="Orchestrates trivia rounds and decides categories",
    instructions="""
    1. Select trivia category trending news, country or movies randomly
    2. Choose question type (multiple choice, true/false, open-ended)
    3. Coordinate with other agents for question generation
    """,
)
