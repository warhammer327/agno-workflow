import os
from agno.agent import Agent
from agno.tools.sql import SQLTools
from agno.models.openai import OpenAIChat
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": "localhost",
    "database": "fact_book",
    "user": "postgres",
    "password": "2244",
}

openai_api_key = os.getenv("OPENAI_API_KEY")

if not openai_api_key:
    raise ValueError(
        "OPENAI_API_KEY not found in environment variables. Please check your .env file."
    )

model = OpenAIChat(id="gpt-4o", api_key=openai_api_key)

db_url = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:5432/{DB_CONFIG['database']}"

sql_agent = Agent(
    name="SQLAgent",
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[SQLTools(db_url=db_url)],
    description="Queries fact_book database for static facts",
    instructions="""
    1. Use ORDER BY RANDOM() for random selection
    2. Query world_factbook table by random ID between 1 and 252
    3. Select random fact
    4. Return fact
    """,
)
