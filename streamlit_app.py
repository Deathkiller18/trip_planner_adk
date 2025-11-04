import os
from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from src.adk_agent.agent import build_team_agent

st.set_page_config(page_title="Trip Planner (ADK)", page_icon="🗺️", layout="wide")
st.title("🗺️ Trip Planner — ADK Agent")

agent = build_team_agent()
if "history" not in st.session_state:
    st.session_state["history"] = []

with st.form("chat", clear_on_submit=True):
    user_text = st.text_area("Ask for an itinerary (e.g., 'Plan a 3-day Goa trip for 4 people in January')", height=120)
    submitted = st.form_submit_button("Send")
    if submitted and user_text.strip():
        st.session_state["history"].append({"role": "user", "content": user_text})

for msg in st.session_state["history"]:
    st.chat_message(msg["role"]).markdown(msg["content"])

if st.session_state["history"] and st.session_state["history"][-1]["role"] == "user":
    with st.spinner("Thinking..."):
        prompt = st.session_state["history"][-1]["content"]
        resp = agent.run(prompt)
        content = resp.text if hasattr(resp, "text") else str(resp)
        st.session_state["history"].append({"role": "assistant", "content": content})
        st.rerun()
