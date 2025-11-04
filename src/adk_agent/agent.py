import os
from google.adk.agents import LlmAgent, AgentTeam
from google.adk.models import Model

from .tools.travel_tools import (
    get_weather, get_popular_places, get_events_info, search_hotels,
    transport_options, optimize_itinerary, social_media_suggestions,
    save_trip_plan, payment_checkout, live_disruption_alerts
)

SYSTEM_PROMPT = """
You are a helpful multilingual travel planner.
Always create structured day-wise itineraries with times (09:00, 10:30 etc.).
Keep vegetarian/non-vegetarian preferences in mind if provided.
When budget and transport are specified, strictly follow them.
Prefer calling tools to fetch weather, hotels, events and to save the plan.
Return human-friendly markdown with sections: Overview, Day Plans, Logistics, Costs, Weather, Links.
""".strip()

def _model():
    return Model.google_genai(model_name="gemini-1.5-flash", api_key=os.environ.get("GOOGLE_API_KEY"))

def build_team_agent() -> AgentTeam:
    planner = LlmAgent(
        name="planner",
        system_prompt=SYSTEM_PROMPT + "\nYou are the trip planner focusing on activities and schedule.",
        model=_model(),
        tools=[
            get_weather, get_popular_places, get_events_info, optimize_itinerary,
            social_media_suggestions, live_disruption_alerts
        ],
    )

    booker = LlmAgent(
        name="booker",
        system_prompt=SYSTEM_PROMPT + "\nYou are the trip booker focusing on transport, hotels and cost.",
        model=_model(),
        tools=[search_hotels, transport_options, payment_checkout, save_trip_plan],
    )

    team = AgentTeam(
        name="trip-team",
        agents=[planner, booker],
        routing_prompt=(
            "Route user requests first to the planner. If the user asks about hotels, costs or tickets, "
            "route to the booker. Otherwise keep using planner. After the booker responds, hand back to planner "
            "to finalize and call save_trip_plan."
        ),
        model=_model(),
    )
    return team
