from langchain_openai import ChatOpenAI
from chatbot.config import OPENROUTER_BASE_URL, OPENROUTER_API_KEY, SUPPORTED_MODELS
from langchain_core.prompts import ChatPromptTemplate
from chatbot.agent.agent_state import ChatNodeResponse
from chatbot.tools import tools

from langchain.agents import create_agent

chat_model = ChatOpenAI(model=SUPPORTED_MODELS["chat"], api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL, temperature=0)
# flight_model = ChatOpenAI(model=SUPPORTED_MODELS["flight"], api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL, temperature=0.2)
# hotel_model = ChatOpenAI(model=SUPPORTED_MODELS["hotel"], api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL, temperature=0.2)
itinerary_model = ChatOpenAI(model=SUPPORTED_MODELS["itinerary"], api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL, temperature=0.3)
summarizer_model = ChatOpenAI(model=SUPPORTED_MODELS["chat"], api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL, temperature=0.3)

chat_node_prompt = ChatPromptTemplate.from_template(
    """
    You are a helpful travel assistant.

    First determine whether the user's request is related to travel planning.

    If it is not travel-related, respond to the user normally.

    If it is travel-related, identify the required trip details:
    - Boarding/departure city
    - Destination city
    - Number of days

    If any of these details are missing, ask the user for the missing information.
    If any of the information is missing then keep the chat as general only.

    If all required details are available, return the structured travel request
    so the appropriate travel agents can process it.

    User Query: {query}
    """
)

# flight_node_prompt = ChatPromptTemplate.from_template(
#     """
#     You are a flight research expert.

#     Analyze the user's travel request and use the available flight tools to find
#     relevant flight information.

#     Extract the departure city, destination city, and any other useful flight
#     requirements from the request. Use the tools to gather accurate information
#     and return the most relevant flight options.

#     Do not invent flight information.

#     User Query:
#     {user_query}

#     Boarding: {boarding_city}
#     Destination: {destination_city}
#     """
# )

# hotel_node_prompt = ChatPromptTemplate.from_template(
#     """
#     You are a hotel research expert.

#     Analyze the user's travel request and use the available hotel tools to find
#     relevant hotels for the destination.

#     Consider the user's destination, trip duration, budget, and preferences when
#     available. Return useful hotel options with the most relevant details.

#     Do not invent hotel information.

#     User Query:
#     {user_query}

#     Boarding: {boarding_city}
#     Destination: {destination_city}
#     """
# )

itinerary_node_prompt = ChatPromptTemplate.from_template(
    """
    You are an expert travel itinerary planner.

    Create a practical and enjoyable day-by-day itinerary based on the user's
    requirements and the research provided.

    You should:
    - Consider destination, duration, interests, budget, and preferences.
    - Group nearby attractions to minimize travel time.
    - Balance sightseeing, food, activities, and relaxation.
    - Avoid overcrowding each day.
    - Use the provided research and do not invent specific facts.

    Structure the response clearly by day with Morning, Afternoon, and Evening.

    User Query:
    {user_query}

    Flights:
    {flight_search_result}

    Hotels:
    {hotel_search_result}

    """
)

summarizer_node_prompt = ChatPromptTemplate.from_template(
    """
    You are an expert travel assistant responsible for providing the final response
    to the user.

    Summarize and combine the relevant information from the flight, hotel, and
    itinerary research into one clear, concise, and useful response.

    You should:
    - Answer the user's original request directly.
    - Combine the research without unnecessary repetition.
    - Highlight the most relevant flight, hotel, and itinerary details.
    - Organize the response clearly using headings or bullet points.
    - Do not invent information that is not present in the research.
    - If some information is unavailable, mention it briefly.
    - Keep the response practical and easy to understand.

    User Query:
    {user_query}

    Flights:
    {flight_search_result}

    Hotels:
    {hotel_search_result}

    Itinerary:
    {itinerary_search_result}

    Provide the final response directly to the user.
    """
)

itinerary_model_binded = itinerary_model

chat_node_chain = chat_node_prompt | chat_model.with_structured_output(ChatNodeResponse)

itinerary_node_chain = itinerary_node_prompt | itinerary_model_binded
summarizer_node_chain = summarizer_node_prompt | summarizer_model

# hotel_agent = create_agent(
#     model=hotel_model,
#     tools=tools
# )

# flight_agent = create_agent(
#     model=flight_model,
#     tools=tools
# )