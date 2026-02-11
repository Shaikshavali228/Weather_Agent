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

question = input_json["request"]["payload"]["question"]["text"]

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
# EXECUTION (NO INTENT)
# -------------------------------

location = get_location()
current_time = get_current_time()
current_weather, forecast = get_weather(
    location["latitude"],
    location["longitude"]
)

# -------------------------------
# RESPONSE FORMATTING
# -------------------------------

response_text = f"""
You are currently in {location['city']}, {location['region']}, {location['country']}.

Current time: {current_time}

Current temperature: {current_weather['temperature']}°C
Wind speed: {current_weather['windspeed']} km/h

Next 12 hours:
"""

for t, temp in forecast:
    hour = t.split("T")[1]
    response_text += f"{hour}: {temp}°C\n"

# -------------------------------
# OPTIONAL: OLLAMA NATURAL RESPONSE
# -------------------------------

final = ollama.chat(
    model="llama2",
    messages=[
        {"role": "system", "content": "Summarize clearly."},
        {"role": "user", "content": response_text}
    ]
)

print(final["message"]["content"])
