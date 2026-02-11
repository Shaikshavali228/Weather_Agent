import requests
from datetime import datetime
import ollama

print("\n💬 Ollama Weather Agent Ready (type 'exit' to quit)\n")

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
# CHAT LOOP
# -------------------------------

while True:

    question = input("You: ")

    if question.lower() == "exit":
        print("Bot: Goodbye 👋")
        break

    # Always fetch tools
    location = get_location()
    current_time = get_current_time()
    current_weather, forecast = get_weather(
        location["latitude"],
        location["longitude"]
    )

    # Prepare tool context
    context = f"""
User question: {question}

Location: {location['city']}, {location['region']}, {location['country']}
Current time: {current_time}
Temperature: {current_weather['temperature']}°C
Wind speed: {current_weather['windspeed']} km/h

Next 12 hours:
"""

    for t, temp in forecast:
        hour = t.split("T")[1]
        context += f"{hour}: {temp}°C\n"

    # Ask Ollama to answer naturally
    response = ollama.chat(
        model="llama2",
        messages=[
            {"role": "system", "content": "Answer naturally like a helpful assistant."},
            {"role": "user", "content": context}
        ]
    )

    print("\nBot:", response["message"]["content"], "\n")
