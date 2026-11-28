
import os
import json
import time
import requests
import streamlit as st

from dotenv import load_dotenv
from langchain.tools import tool

# Load environment variables from .env (for local use)
load_dotenv()


def get_weather_api_key():
    """
    Read WeatherAPI key from Streamlit Secrets or local .env file.
    """

    try:
        key = st.secrets.get("WEATHER_API_KEY")
    except Exception:
        key = None

    return key or os.getenv("WEATHER_API_KEY")


@tool
def get_weather_forecast(city: str) -> str:
    """
    Fetch live weather and next 24 hours of hourly forecast
    for any city in the world using WeatherAPI.
    """

    api_key = get_weather_api_key()

    if not api_key:
        return (
            "Error: WEATHER_API_KEY is missing from "
            "Streamlit Secrets or .env file."
        )

    url = "https://api.weatherapi.com/v1/forecast.json"

    params = {
        "key": api_key,
        "q": city,
        "days": 2,
        "alerts": "yes",
        "aqi": "no"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        data = response.json()

        if "error" in data:
            return f"Weather API Error: {data['error']['message']}"

        response.raise_for_status()

        location = data["location"]
        current = data["current"]

        # Get next 24 hours of hourly forecast
        current_time = int(time.time())
        next_24_hours = []

        for forecast_day in data["forecast"]["forecastday"]:
            for hour in forecast_day.get("hour", []):

                hour_time = hour.get("time_epoch", 0)

                if current_time <= hour_time <= current_time + 86400:
                    next_24_hours.append({
                        "time": hour["time"],
                        "temperature_c": hour["temp_c"],
                        "condition": hour["condition"]["text"],
                        "humidity": hour["humidity"],
                        "wind_kph": hour["wind_kph"],
                        "wind_gust_kph": hour["gust_kph"],
                        "pressure_mb": hour["pressure_mb"],
                        "cloud_cover": hour["cloud"],
                        "precipitation_mm": hour["precip_mm"],
                        "rain_probability": hour["chance_of_rain"],
                        "will_it_rain": hour["will_it_rain"],
                        "uv_index": hour["uv"]
                    })

        # Current weather
        current_weather = {
            "temperature_c": current["temp_c"],
            "feels_like_c": current["feelslike_c"],
            "condition": current["condition"]["text"],
            "humidity": current["humidity"],
            "wind_kph": current["wind_kph"],
            "wind_gust_kph": current["gust_kph"],
            "pressure_mb": current["pressure_mb"],
            "cloud_cover": current["cloud"],
            "uv_index": current["uv"]
        }

        # Weather alerts
        alerts = data.get("alerts", {}).get("alert", [])

        alert_information = []

        for alert in alerts:
            alert_information.append({
                "headline": alert.get("headline"),
                "severity": alert.get("severity"),
                "description": alert.get("desc"),
                "effective": alert.get("effective"),
                "expires": alert.get("expires")
            })

        # Final weather report
        weather_report = {
            "location": {
                "city": location["name"],
                "region": location["region"],
                "country": location["country"],
                "local_time": location["localtime"]
            },
            "current_weather": current_weather,
            "next_24_hours": next_24_hours,
            "weather_alerts": alert_information
        }

        return json.dumps(
            weather_report,
            indent=2,
            ensure_ascii=False
        )

    except requests.exceptions.RequestException as error:
        return f"Weather API connection error: {str(error)}"

    except (KeyError, ValueError, TypeError) as error:
        return f"Weather data processing error: {str(error)}"


def get_weather_data(city: str) -> dict:
    """
    Fetch structured weather data for the Streamlit dashboard.
    """

    api_key = get_weather_api_key()

    if not api_key:
        raise ValueError(
            "WEATHER_API_KEY is missing from Streamlit Secrets or .env file."
        )

    url = "https://api.weatherapi.com/v1/forecast.json"

    params = {
        "key": api_key,
        "q": city,
        "days": 2,
        "alerts": "yes",
        "aqi": "no"
    }

    response = requests.get(url, params=params, timeout=20)

    data = response.json()

    if "error" in data:
        raise ValueError(data["error"]["message"])

    response.raise_for_status()

    location = data["location"]
    current = data["current"]

    current_time = int(time.time())
    next_24_hours = []

    for forecast_day in data["forecast"]["forecastday"]:
        for hour in forecast_day.get("hour", []):

            hour_time = hour.get("time_epoch", 0)

            if current_time <= hour_time <= current_time + 86400:
                next_24_hours.append({
                    "time": hour["time"],
                    "temperature_c": hour["temp_c"],
                    "condition": hour["condition"]["text"],
                    "humidity": hour["humidity"],
                    "wind_kph": hour["wind_kph"],
                    "precipitation_mm": hour["precip_mm"],
                    "rain_probability": hour["chance_of_rain"]
                })

    return {
        "location": {
            "city": location["name"],
            "region": location["region"],
            "country": location["country"],
            "local_time": location["localtime"]
        },
        "current_weather": {
            "temperature_c": current["temp_c"],
            "feels_like_c": current["feelslike_c"],
            "condition": current["condition"]["text"],
            "humidity": current["humidity"],
            "wind_kph": current["wind_kph"],
            "wind_gust_kph": current["gust_kph"],
            "pressure_mb": current["pressure_mb"],
            "cloud_cover": current["cloud"],
            "uv_index": current["uv"]
        },
        "next_24_hours": next_24_hours
    }
