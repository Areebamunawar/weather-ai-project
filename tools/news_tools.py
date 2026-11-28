
import os
import requests

from dotenv import load_dotenv

load_dotenv()

NEWS_API_KEY = os.getenv("NEWS_API_KEY")



def get_weather_news(city: str) -> list:
    """
    Fetch city-specific weather news and filter irrelevant articles.
    """

    if not NEWS_API_KEY:
        raise ValueError("NEWS_API_KEY is missing from .env file.")

    url = "https://newsapi.org/v2/everything"

    params = {
        "q": f'"{city}" AND (weather OR rain OR rainfall OR storm OR flood)',
        "sortBy": "publishedAt",
        "language": "en",
        "pageSize": 100,
        "apiKey": NEWS_API_KEY
    }

    response = requests.get(url, params=params, timeout=20)
    data = response.json()

    if response.status_code != 200:
        raise ValueError(data.get("message", "Unable to fetch news."))

    weather_keywords = [
        "weather", "rain", "rainfall", "storm",
        "flood", "temperature", "forecast",
        "thunderstorm", "cyclone", "heatwave"
    ]

    articles = []

    for article in data.get("articles", []):

        title = article.get("title") or ""
        description = article.get("description") or ""

        text = f"{title} {description}".lower()

        city_mentioned = city.lower() in text
        weather_related = any(
            word in text for word in weather_keywords
        )

        city_mentioned = city.lower() in text
        if city_mentioned and weather_related:
            articles.append({
                "title": title,
                "description": description,
                "source": article.get("source", {}).get("name"),
                "url": article.get("url"),
                "published_at": article.get("publishedAt")
            })

    return articles
