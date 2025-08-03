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

model = OpenAIChat(id="gpt-4o", api_key=openai_api_key)

question_generator = Agent(
    name="QuestionGenerator",
    model=model,
    description="Converts facts into engaging trivia questions",
    instructions="""
    1. Transform raw fact into clear question
    2. Ensure question is unambiguous 
    3. Match specified difficulty level
    """,
)

distractor_creator = Agent(
    name="DistractorCreator",
    model=model,
    description="Creates plausible wrong answers",
    instructions="""
    1. Generate 3 believable incorrect options
    2. Ensure distractors are challenging but fair
    3. Avoid obviously wrong answers
    """,
)

question_team = Team(
    name="QuestionBuildingTeam",
    members=[question_generator, distractor_creator],
    mode="coordinate",  # Leader delegates tasks
    enable_agentic_context=True,
)
