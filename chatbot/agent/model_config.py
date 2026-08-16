import os
from dotenv import load_dotenv
load_dotenv()

SUPPORTED_MODELS = {
    "chat": "nvidia/nemotron-3-ultra-550b-a55b:free",
    "flight": "google/gemma-4-26b-a4b-it:free",
    "hotel": "google/gemma-4-26b-a4b-it:free",
    "itinerary": "nvidia/nemotron-3-ultra-550b-a55b:free"
}

api_key = os.getenv("OPENROUTER_API_KEY")
base_url = "https://openrouter.ai/api/v1"