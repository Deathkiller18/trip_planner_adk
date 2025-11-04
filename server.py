from fastapi import FastAPI
from pydantic import BaseModel
from src.adk_agent.agent import build_team_agent

app = FastAPI(title="Trip Planner ADK API")
agent = build_team_agent()

class ChatIn(BaseModel):
    message: str

@app.post("/chat")
def chat(inp: ChatIn):
    resp = agent.run(inp.message)
    text = resp.text if hasattr(resp, "text") else str(resp)
    return {"reply": text}
