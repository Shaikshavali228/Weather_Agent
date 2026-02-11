import json
import requests
from datetime import datetime
import ollama

# -------------------------------
# INPUT JSON
# -------------------------------

input_json = {
    "request": {
        "meta": {
            "request_id": "abc123",
            "source": "bruno"
        },
        "payload": {
            "question": {
                "text": "what is the current weather?"
            }
        }
    }
}

question_text = input_json["request"]["payload"]["question"]["text"].lower()

# -------------------------------
# INTENT EXTRACTION (OPTIONAL LLM)
# -------------------------------

intent = {}

try:
    intent_prompt = f"""
Extract intent.

Allowed:
time
location
weather

Return ONLY JSON:
{{"need":["time"]}}

Question:
{question_text}
"""

    res = ollama.chat(
        model="llama2",
        messages=[{"role": "user", "content": intent_prompt}]
    )

    raw = res["message"]["content"]

    start = raw.find("{")
    end = raw.rfind("}") + 1
    intent = json.loads(raw[start:end])

except:
    intent = {}

# -------------------------------
# HARD FALLBACK (RULE BASED)
# -------------------------------

needs = []

if "time" in question_text:
    needs.append("time")

if "where" in question_text or "location" in question_text:
    needs.append("location")

if "weather" in question_text or "temperature" in question_text:
    needs.append("weather")

if not needs:
    needs.append("weather")

intent["need"] = needs

# -------------------------------
# TOOLS
# -------------------------------

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_location():
    data = requests.get("https://ipinfo.io/json").json()
    lat, lon = data["loc"].split(",")

    return {
        "city": data["city"],
        "region": data["region"],
        "country": data["country"],
        "latitude": lat,
        "longitude": lon
    }

def get_weather(lat, lon):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&current_weather=true"
        "&hourly=temperature_2m"
    )

    data = requests.get(url).json()

    current = data["current_weather"]
    times = data["hourly"]["time"][:12]
    temps = data["hourly"]["temperature_2m"][:12]

    return current, list(zip(times, temps))

# -------------------------------
# EXECUTION
# -------------------------------

output = []
location_cache = None

# TIME
if "time" in intent["need"]:
    output.append(f"The current time is {get_current_time()}. ")

# LOCATION
if "location" in intent["need"] or "weather" in intent["need"]:
    location_cache = get_location()

if "location" in intent["need"]:
    output.append(
        f"You are currently in {location_cache['city']}, "
        f"{location_cache['region']}, {location_cache['country']}. "
    )

# WEATHER
if "weather" in intent["need"]:
    current, forecast = get_weather(
        location_cache["latitude"],
        location_cache["longitude"]
    )

    output.append(
        f"The current temperature is {current['temperature']}°C "
        f"with wind speed {current['windspeed']} km per hour. "
    )

    parts = []
    for t, temp in forecast:
        hour = t.split("T")[1]
        parts.append(f"{hour}: {temp}°C")

    output.append("Next 12 hour forecast: " + ", ".join(parts))

# -------------------------------
# FINAL OUTPUT
# -------------------------------

print("".join(output))
