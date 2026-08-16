from langchain_openai import ChatOpenAI
from agent.model_config import base_url, api_key, SUPPORTED_MODELS

chat_model = ChatOpenAI(model=SUPPORTED_MODELS["chat"], api_key=api_key, base_url=base_url, temperature=0.3)
flight_model = ChatOpenAI(model=SUPPORTED_MODELS["flight"], api_key=api_key, base_url=base_url, temperature=0.2)
hotel_model = ChatOpenAI(model=SUPPORTED_MODELS["hotel"], api_key=api_key, base_url=base_url, temperature=0.2)
itinerary_model = ChatOpenAI(model=SUPPORTED_MODELS["itinerary"], api_key=api_key, base_url=base_url, temperature=0.3)
