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
                "text": "what is the current location of mine?"
            }
        }
    }
}

# -------------------------------
# STEP 1: Extract question from nested JSON
# -------------------------------
question_text = input_json["request"]["payload"]["question"]["text"]

# -------------------------------
# STEP 2: Ask llama2 to understand intent
# -------------------------------
intent_prompt = f"""
You are an intent extractor.
From the question, decide what data is needed.

Allowed values: time, location, weather

Respond ONLY in JSON like:
{{ "need": ["time"] }}

Question: "{question_text}"
"""

intent_response = ollama.chat(
    model="llama2",
    messages=[{"role": "user", "content": intent_prompt}]
)

intent = json.loads(intent_response["message"]["content"])

# -------------------------------
# TOOL FUNCTIONS (REAL DATA)
# -------------------------------
def get_current_time():
    return datetime.now().isoformat()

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
        f"?latitude={lat}&longitude={lon}&current_weather=true"
    )
    return requests.get(url).json()["current_weather"]

# -------------------------------
# STEP 3: Execute tools based on intent
# -------------------------------
response_data = {}
location_cache = None

if "time" in intent["need"]:
    response_data["current_time"] = get_current_time()

if "location" in intent["need"]:
    location_cache = get_location()
    response_data["location"] = location_cache

if "weather" in intent["need"]:
    if not location_cache:
        location_cache = get_location()
    response_data["weather"] = get_weather(
        location_cache["latitude"],
        location_cache["longitude"]
    )

# -------------------------------
# STEP 4: Final JSON response
# -------------------------------
final_response = {
    "request_id": input_json["request"]["meta"]["request_id"],
    "status": "success",
    "response": response_data
}

print(json.dumps(final_response, indent=2))
