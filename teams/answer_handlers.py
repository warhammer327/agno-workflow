import os
from agno.team import Team
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from dotenv import load_dotenv

load_dotenv()

openai_api_key = os.getenv("OPENAI_API_KEY")

if not openai_api_key:
    raise ValueError(
        "OPENAI_API_KEY not found in environment variables. Please check your .env file."
    )

model = OpenAIChat(id="gpt-4o-mini", api_key=openai_api_key)

answer_validator = Agent(
    name="AnswerValidator",
    model=model,
    description="Validates user answers and provides feedback",
    instructions="""
    1. Check if answer matches correct option
    2. Handle variations in user input
    3. Provide immediate feedback
    """,
)

hint_provider = Agent(
    name="HintProvider",
    model=model,
    description="Generates progressive hints",
    instructions="""
    1. Create subtle hints without giving away answer
    2. Provide educational context
    3. Encourage learning
    """,
)

answer_team = Team(
    name="AnswerHandlingTeam",
    members=[answer_validator, hint_provider],
    mode="collaborate",  # All agents work on same task
    enable_agentic_context=True,
)
