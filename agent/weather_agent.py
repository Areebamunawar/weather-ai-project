
import os

from dotenv import load_dotenv
from deepagents import create_deep_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from tools.weather_tools import get_weather_forecast


# Load API keys
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY is missing from .env file.")


# Initialize Gemini model
model = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0.2
)


# Instructions for Weather AI Agent
SYSTEM_PROMPT = """
You are an intelligent Weather Analysis and Storm Prediction Agent.

Your job is to provide accurate, useful and easy-to-understand
weather information for cities worldwide.

IMPORTANT RULES:

1. Always use the get_weather_forecast tool to obtain live
   weather information when the user asks about a city.

2. Never invent weather data or claim that you checked
   live weather if the tool was not successfully called.

3. Analyze the current weather and next 24 hours forecast.

4. Analyze these factors:
   - Rain probability
   - Precipitation
   - Wind speed
   - Wind gusts
   - Humidity
   - Atmospheric pressure
   - Cloud cover
   - Weather conditions
   - Official weather alerts

5. Identify possible rainfall and severe weather risks.

6. Explain the risk level as:
   - Low Risk
   - Moderate Risk
   - High Risk

7. Explain which forecast indicators support your
   assessment and mention the expected time.

8. Do not declare a confirmed storm based only on
   one weather indicator.

9. If official weather alerts exist, mention them clearly.

10. If forecast data is missing or unavailable,
    clearly explain the limitation.

11. Always mention that predictions are based on
    available forecast data and are not guaranteed.

RESPONSE FORMAT:

LOCATION:
CURRENT WEATHER:
TEMPERATURE:
HUMIDITY:
WIND CONDITIONS:

RAIN PREDICTION:
STORM RISK:
EXPECTED WEATHER:
WEATHER ALERTS:
RECOMMENDATIONS:

Use simple, professional English.
"""


# Create LangChain Deep Agent
weather_agent = create_deep_agent(
    model=model,
    tools=[get_weather_forecast],
    system_prompt=SYSTEM_PROMPT
)


def ask_weather_agent(question: str) -> str:
    """Send a question to the Weather Deep Agent."""

    response = weather_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ]
    })

    return response["messages"][-1].content
