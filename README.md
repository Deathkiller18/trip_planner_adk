# Trip Planner — Google ADK (Agents Development Kit)

This project converts your Streamlit trip-planner agent into **Google ADK** so you can run it
locally with the ADK web UI and deploy it to Google Cloud (e.g., Cloud Run or Agent Engine).

## Quick start (local)

```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # put your GOOGLE_API_KEY
adk web app.py
```

Open the printed URL to use the built-in ADK chat UI.

> If `adk` is not found, try: `python -m google.adk.cli web app.py`

## Files

- `app.py` — Exposes an ADK `agent` (required for `adk web app.py`).
- `src/adk_agent/agent.py` — Builds a **Planner** agent and a **Booker** agent (team-of-agents) and wires tools.
- `src/adk_agent/tools/travel_tools.py` — Your trip tools ported from Streamlit (weather via Open‑Meteo, hotels/events stubs, etc.).
- `streamlit_app.py` — Optional tiny Streamlit wrapper that calls the ADK agent.
- `Dockerfile` — Container for Cloud Run; entrypoint runs the ADK web server.
- `.env.example` — Put your `GOOGLE_API_KEY` here (or use Vertex later).

## Run with Streamlit (optional)

```bash
streamlit run streamlit_app.py
```

## Deploy to Cloud Run (one simple way)

```bash
gcloud builds submit --tag gcr.io/$PROJECT_ID/trip-planner-adk
gcloud run deploy trip-planner-adk --image gcr.io/$PROJECT_ID/trip-planner-adk   --platform managed --allow-unauthenticated --region us-central1   --set-env-vars GOOGLE_API_KEY=YOUR_KEY
```

This uses the ADK web UI in a container. For production APIs, wrap the agent using FastAPI
(see `server.py` stub) or deploy to **Vertex AI Agent Engine**.
