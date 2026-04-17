# weather_api/views.py

import requests
import json
from django.shortcuts import render
from .models import WeatherData


def weather_home(request):
    city = request.GET.get("city", "Delhi").strip()
    error = None
    latest = None

    try:
        url = f"https://wttr.in/{city}?format=j1"
        response = requests.get(url, timeout=5)
        data = response.json()

        if "current_condition" not in data:
            error = "City not found. Please enter a valid city name."

        else:
            current = data["current_condition"][0]

            temp = float(current["temp_C"])
            humidity = int(current["humidity"])
            wind = float(current["windspeedKmph"])
            desc = current["weatherDesc"][0]["value"]

            WeatherData.objects.create(
                city=city.title(),
                temperature=temp,
                humidity=humidity,
                wind_speed=wind,
                description=desc
            )

            latest = WeatherData.objects.last()

    except requests.exceptions.Timeout:
        error = "Request timeout. Please try again."

    except requests.exceptions.ConnectionError:
        error = "Internet connection issue."

    except Exception:
        error = "Something went wrong."

    history = WeatherData.objects.order_by("-created_at")[:7]

    cities = [item.city for item in history][::-1]
    temps = [item.temperature for item in history][::-1]

    return render(request, "index.html", {
        "weather": latest,
        "error": error,
        "cities": json.dumps(cities),
        "temps": json.dumps(temps),
    })