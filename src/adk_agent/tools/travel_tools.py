import os
import json
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict

import requests
from google.adk.tools.function_tool import function_tool

def _ok(data: Any) -> Dict[str, Any]:
    return {"ok": True, "data": data}

def _err(msg: str) -> Dict[str, Any]:
    return {"ok": False, "error": msg}

@function_tool()
def get_weather(location: str, trip_date: str) -> Dict[str, Any]:
    """Get daily forecast (tmax/tmin/precip prob) for `location` on YYYY-MM-DD using Open‑Meteo."""
    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": location, "count": 1},
            timeout=10,
        ).json()
        if not geo.get("results"):
            return _err("Location not found")
        lat = geo["results"][0]["latitude"]
        lon = geo["results"][0]["longitude"]
        fc = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "daily": [
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_probability_mean",
                ],
                "timezone": "auto",
            },
            timeout=10,
        ).json()
        daily = fc.get("daily", {})
        if not daily:
            return _err("No forecast data")
        dates = daily.get("time", [])
        if trip_date not in dates:
            return _err("Requested date outside forecast range")
        i = dates.index(trip_date)
        precip_series = daily.get("precipitation_probability_mean") or []
        precip_val = precip_series[i] if i < len(precip_series) else None
        return _ok(
            {
                "date": trip_date,
                "tmax": daily["temperature_2m_max"][i],
                "tmin": daily["temperature_2m_min"][i],
                "precip_prob": precip_val,
            }
        )
    except Exception as e:
        return _err(str(e))

@function_tool()
def get_popular_places(location: str, max_results: int = 10) -> Dict[str, Any]:
    """Return a stub list of popular places for a city (replace with Places API later)."""
    sample = [
        {"name": "Baga Beach", "type": "Beach", "cost": "free", "best_time": "evening"},
        {"name": "Fort Aguada", "type": "Fort", "cost": 50, "best_time": "sunset"},
        {"name": "Basilica of Bom Jesus", "type": "Church", "cost": 0, "best_time": "morning"},
        {"name": "Anjuna Flea Market", "type": "Market", "cost": 0, "best_time": "Wednesday"},
    ]
    return _ok(sample[:max_results])

@function_tool()
def get_events_info(location: str, start: str, end: str, max_results: int = 10) -> Dict[str, Any]:
    """Return a stub list of events between dates (replace with Ticketmaster/Meetup/etc.)."""
    return _ok(
        [
            {"title": "Beach Music Night", "date": start, "venue": "Baga Beach"},
            {"title": "Goan Food Fest", "date": end, "venue": "Candolim"},
        ][:max_results]
    )

@function_tool()
def search_hotels(area: str, budget_per_night: int = 5000, rooms: int = 1, nights: int = 3) -> Dict[str, Any]:
    """Return stub hotel search results filtered by budget; compute total by nights."""
    base = [
        {"name": "Sea Breeze Resort", "area": area, "price": 4200, "rating": 4.2},
        {"name": "Palm Grove Inn", "area": area, "price": 5600, "rating": 4.4},
        {"name": "Lagoon Stay", "area": area, "price": 3500, "rating": 4.0},
    ]
    fit = [h for h in base if h["price"] <= budget_per_night]
    total = [dict(h, total_cost=h["price"] * nights * rooms) for h in fit]
    return _ok(total)

@function_tool()
def transport_options(source: str, dest: str, date_str: str) -> Dict[str, Any]:
    """Return stub flight/train/bus options between `source` and `dest` on `date_str`."""
    return _ok(
        [
            {"mode": "flight", "carrier": "IndiGo", "depart": f"{date_str} 08:15", "arrive": f"{date_str} 10:00", "price": 4500},
            {"mode": "train", "number": "22951", "depart": f"{date_str} 18:30", "arrive": f"{date_str} 06:45+1", "price": 1200},
            {"mode": "bus", "operator": "VRL", "depart": f"{date_str} 21:00", "arrive": f"{date_str} 08:00+1", "price": 900},
        ]
    )

@function_tool()
def optimize_itinerary(day_plan_json: str) -> Dict[str, Any]:
    """Greedy itinerary optimizer: sort by priority desc, then end time, add 30m buffers."""
    try:
        import json
        items = json.loads(day_plan_json)
        items = sorted(
            items,
            key=lambda x: (-int(x.get("priority", 3)), x.get("end", "23:59"), int(x.get("est_minutes", 60))),
        )
        from datetime import datetime as _dt, timedelta
        cur = None
        if items:
            cur = _dt.strptime(items[0].get("start", "09:00"), "%H:%M")
        for it in items:
            if cur is None:
                cur = _dt.strptime(it.get("start", "09:00"), "%H:%M")
            it["scheduled_start"] = cur.strftime("%H:%M")
            cur = cur + timedelta(minutes=int(it.get("est_minutes", 60)) + 30)
        return _ok(items)
    except Exception as e:
        return _err(f"Optimization input error: {e}")

@function_tool()
def social_media_suggestions(location: str) -> Dict[str, Any]:
    """Suggest photo spots and hashtags for the given location (stub)."""
    return _ok(
        {
            "photo_spots": ["Fort Aguada viewpoint", "Candolim beach dunes", "Fontainhas street art"],
            "hashtags": ["#GoaDiaries", "#SunsetVibes", "#TravelWithAI"],
        }
    )

@function_tool()
def save_trip_plan(plan_json: str) -> Dict[str, Any]:
    """Save trip plan to JSON/HTML; PDF if WeasyPrint is available. Returns file paths."""
    obj = plan_json
    if isinstance(obj, str):
        try:
            obj = json.loads(obj)
        except Exception:
            obj = {"raw": plan_json}
    if isinstance(obj, list):
        plan = {"id": str(uuid.uuid4()), "overview": "Auto-wrapped from list", "days": obj}
    elif isinstance(obj, dict):
        plan = obj
        plan.setdefault("id", str(uuid.uuid4()))
    else:
        plan = {"id": str(uuid.uuid4()), "raw": obj}

    base = f"trip_plan_{plan['id']}"
    json_path, html_path = f"{base}.json", f"{base}.html"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)

    html = "<html><body><h1>Trip Plan</h1><pre>" + json.dumps(plan, indent=2, ensure_ascii=False) + "</pre></body></html>"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    pdf_exists = False
    try:
        from weasyprint import HTML  # optional
        pdf_path = f"{base}.pdf"
        HTML(string=html).write_pdf(pdf_path)
        pdf_exists = True
    except Exception:
        pass

    out = {"json": os.path.abspath(json_path), "html": os.path.abspath(html_path)}
    if pdf_exists:
        out["pdf"] = os.path.abspath(pdf_path)
    return _ok(out)

@function_tool()
def payment_checkout(amount_in_inr: int, reference: str = "TRIP-DEMO") -> Dict[str, Any]:
    """Mock payment; return pending status + a fake payment link."""
    return _ok({"status": "PENDING", "amount": amount_in_inr, "payment_link": f"https://example.com/pay/{reference}"})

@function_tool()
def live_disruption_alerts(location: str, window_hours: int = 24) -> Dict[str, Any]:
    """Stub live alerts for disruptions; replace with real feeds later."""
    return _ok({"alerts": [f"No major disruptions expected in {location} next {window_hours}h."]})
