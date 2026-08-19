from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
AVIATION_API_KEY = os.getenv("AVIATION_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

AVIATION_API_BASE_URL = os.getenv(
    "AVIATION_API_BASE_URL",
    "https://api.aviationstack.com/v1/flights",
)

SUPPORTED_MODELS = {
    "chat": "google/gemma-4-26b-a4b-it:free",
    "flight": "google/gemma-4-26b-a4b-it:free",
    "hotel": "google/gemma-4-26b-a4b-it:free",
    "itinerary": "nvidia/nemotron-3-ultra-550b-a55b:free"
}

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"