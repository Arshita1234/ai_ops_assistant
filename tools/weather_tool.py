import os
import requests
from typing import Dict, Any

def current_weather(city: str, units: str = "metric") -> Dict[str, Any]:
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise RuntimeError("Missing OPENWEATHER_API_KEY in environment.")

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key, "units": units}
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()

    main = data.get("main", {})
    wind = data.get("wind", {})
    weather0 = (data.get("weather") or [{}])[0]

    return {
        "city": city,
        "units": units,
        "temperature": main.get("temp"),
        "feels_like": main.get("feels_like"),
        "humidity": main.get("humidity"),
        "condition": weather0.get("description"),
        "wind_speed": wind.get("speed"),
    }
