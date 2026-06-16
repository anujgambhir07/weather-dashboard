# Weather + Air Quality CLI Dashboard
SAE DTU · ForgeTrack 2026 · Tech Track · Week 02

A command-line app that fetches real-time weather and air quality data for any city using the OpenWeatherMap API.

## Features
- Current temperature, feels-like, humidity, wind speed, and condition
- Air Quality Index (AQI) with advisory message (scale 1–5)
- Search history — saves last 5 cities with weather data to a JSON file
- Robust error handling — bad city names, no internet, missing fields
- API key stored securely via `.env` — never committed to git

## Setup

### 1. Clone the repo
```bash
git clone <your-repo-url>
cd weather_dashboard
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get a free API key
Sign up at [openweathermap.org/api](https://openweathermap.org/api) — the free tier is enough.

### 4. Create your `.env` file
```bash
cp .env.example .env
```
Open `.env` and replace `your_key_here` with your actual API key:
```
OPENWEATHER_API_KEY=abc123yourkeyhere
```

### 5. Run the app
```bash
python weather.py
```

## Usage
```
Enter city name: Mumbai         → fetch weather + AQI for Mumbai
Enter city name: history        → show last 5 searches
Enter city name: quit           → exit
```

## Example Output
```
  ╔══ Weather in Mumbai, IN ══
  ║  Temperature  : 31°C (Feels like 36°C)
  ║  Humidity     : 78%
  ║  Wind Speed   : 14.0 km/h
  ║  Condition    : Haze
  ║  Air Quality  : 3 — Moderate
  ║  Advisory     : Sensitive individuals should reduce outdoor activity.
  ╚════════════════════════════════════════
```

## AQI Scale
| Value | Label     |
|-------|-----------|
| 1     | Good      |
| 2     | Fair      |
| 3     | Moderate  |
| 4     | Poor      |
| 5     | Very Poor |

## Notes
- Wind speed is converted from m/s to km/h
- History is saved to `history.json` (excluded from git)
- The `.env` file is excluded from git via `.gitignore`
