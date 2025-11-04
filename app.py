from dotenv import load_dotenv
load_dotenv()

from src.adk_agent.agent import build_team_agent

# ADK looks for a top-level variable named `agent` by default.
agent = build_team_agent()
