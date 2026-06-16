import os
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("OPENWEATHER_API_KEY")
HISTORY_FILE = "history.json"
MAX_HISTORY = 5

AQI_INFO = {
    1: ("Good",      "Air quality is satisfactory. No restrictions."),
    2: ("Fair",      "Air quality is acceptable. Unusually sensitive people should consider reducing prolonged outdoor exertion."),
    3: ("Moderate",  "Sensitive individuals should reduce outdoor activity."),
    4: ("Poor",      "Everyone should reduce prolonged outdoor exertion."),
    5: ("Very Poor", "Everyone should avoid outdoor activity."),
}


# ── History helpers ──────────────────────────────────────────────────────────

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def save_to_history(entry):
    history = load_history()
    # Remove duplicate city if already present
    history = [h for h in history if h.get("city", "").lower() != entry["city"].lower()]
    history.insert(0, entry)
    history = history[:MAX_HISTORY]
    try:
        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=2)
    except IOError as e:
        print(f"  Warning: could not save history — {e}")


def display_history():
    history = load_history()
    if not history:
        print("\n  No search history yet.\n")
        return
    print("\n  ── Last searches ──────────────────────────────")
    for i, h in enumerate(history, 1):
        print(f"  {i}. {h['city']} ({h['searched_at']})")
        print(f"     Temp: {h['temp']}°C | Humidity: {h['humidity']}% | {h['condition']}")
        print(f"     AQI: {h['aqi']} — {h['aqi_label']}")
    print()


# ── API calls ────────────────────────────────────────────────────────────────

def fetch_weather(city):
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    try:
        resp = requests.get(url, params=params, timeout=10)
    except requests.exceptions.ConnectionError:
        print("\n  Error: No internet connection. Please check your network and try again.\n")
        return None
    except requests.exceptions.Timeout:
        print("\n  Error: Request timed out. Please try again.\n")
        return None

    if resp.status_code == 401:
        print("\n  Error: Invalid API key. Check your .env file.\n")
        return None
    if resp.status_code == 404:
        print(f"\n  Error: City '{city}' not found. Please check the spelling and try again.\n")
        return None
    if resp.status_code != 200:
        print(f"\n  Error: Unexpected response from server (status {resp.status_code}).\n")
        return None

    data = resp.json()
    return {
        "city":      data.get("name", city),
        "country":   data.get("sys", {}).get("country", ""),
        "temp":      round(data.get("main", {}).get("temp", 0)),
        "feels_like":round(data.get("main", {}).get("feels_like", 0)),
        "humidity":  data.get("main", {}).get("humidity", "N/A"),
        "wind_speed":round(data.get("wind", {}).get("speed", 0) * 3.6, 1),  # m/s → km/h
        "condition": data.get("weather", [{}])[0].get("description", "N/A").capitalize(),
        "lat":       data.get("coord", {}).get("lat"),
        "lon":       data.get("coord", {}).get("lon"),
    }


def fetch_aqi(lat, lon):
    url = "http://api.openweathermap.org/data/2.5/air_pollution"
    params = {"lat": lat, "lon": lon, "appid": API_KEY}
    try:
        resp = requests.get(url, params=params, timeout=10)
    except requests.exceptions.RequestException:
        return None

    if resp.status_code != 200:
        return None

    data = resp.json()
    try:
        return data["list"][0]["main"]["aqi"]
    except (KeyError, IndexError):
        return None


# ── Display ──────────────────────────────────────────────────────────────────

def display_weather(weather, aqi):
    aqi_label, advisory = AQI_INFO.get(aqi, ("Unknown", "No advisory available.")) if aqi else ("N/A", "Could not retrieve AQI.")

    print()
    print(f"  ╔══ Weather in {weather['city']}, {weather['country']} ══")
    print(f"  ║  Temperature  : {weather['temp']}°C (Feels like {weather['feels_like']}°C)")
    print(f"  ║  Humidity     : {weather['humidity']}%")
    print(f"  ║  Wind Speed   : {weather['wind_speed']} km/h")
    print(f"  ║  Condition    : {weather['condition']}")
    if aqi:
        print(f"  ║  Air Quality  : {aqi} — {aqi_label}")
        print(f"  ║  Advisory     : {advisory}")
    else:
        print(f"  ║  Air Quality  : Data unavailable")
    print(f"  ╚{'═' * 40}")
    print()


# ── Main loop ────────────────────────────────────────────────────────────────

def main():
    if not API_KEY:
        print("\n  Error: OPENWEATHER_API_KEY not found.")
        print("  Create a .env file from .env.example and add your API key.\n")
        return

    # Show last search on startup
    history = load_history()
    if history:
        last = history[0]
        print(f"\n  Last searched: {last['city']} on {last['searched_at']}")

    print("\n  Weather + Air Quality CLI Dashboard")
    print("  Type a city name, 'history' to see past searches, or 'quit' to exit.")

    while True:
        try:
            user_input = input("\n  Enter city name: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n  Goodbye!\n")
            break

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("\n  Goodbye!\n")
            break

        if user_input.lower() == "history":
            display_history()
            continue

        weather = fetch_weather(user_input)
        if not weather:
            continue

        aqi = None
        if weather["lat"] is not None and weather["lon"] is not None:
            aqi = fetch_aqi(weather["lat"], weather["lon"])

        display_weather(weather, aqi)

        aqi_label = AQI_INFO.get(aqi, ("N/A",))[0] if aqi else "N/A"
        save_to_history({
            "city":        weather["city"],
            "country":     weather["country"],
            "temp":        weather["temp"],
            "humidity":    weather["humidity"],
            "condition":   weather["condition"],
            "aqi":         aqi if aqi else "N/A",
            "aqi_label":   aqi_label,
            "searched_at": datetime.now().strftime("%d %b %Y, %H:%M"),
        })


if __name__ == "__main__":
    main()
