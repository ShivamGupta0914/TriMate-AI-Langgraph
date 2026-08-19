

from chatbot.agent.agent_state import AgentState
from chatbot.agent.llm import (
chat_node_chain, itinerary_node_chain,
summarizer_node_chain)
from chatbot.tools import tavily_search
from chatbot.tools.flight_tool import search_flights
from langchain_core.messages import AIMessage

def flight_node(state: AgentState):

    response = search_flights(state["boarding_city"], state["destination_city"])

    return {
        "messages": [AIMessage(content=response)],
        "flight_search_result": response
    }

def hotel_node(state: AgentState):
    hotels = tavily_search(state["query"])
    return {
        "messages": [AIMessage(content=hotels)],
        "hotel_search_result": hotels
    }


def itinerary_node(state: AgentState) -> dict:
    print("searching itinerary....")

    response = itinerary_node_chain.invoke({"user_query": state["query"], "flight_search_result": state["flight_search_result"], "hotel_search_result": state["hotel_search_result"]})
    print("itinerary results....", response)

    return {
        "messages": [AIMessage(content=response.content)],
        "itinerary_search_result": response.content
    }

def chat_node(state: AgentState) -> dict:
    response = chat_node_chain.invoke({"query": state["query"]})

    return {
        "messages": [AIMessage(content=response.message)],
        "intent": response.intent,
        "boarding_city": response.boarding_city,
        "destination_city": response.destination_city,
        "number_of_days": response.number_of_days
    }

def summarizer_node(state: AgentState) -> dict:
    print("summarizing....")
    response = summarizer_node_chain.invoke({"user_query": state["query"], "flight_search_result": state["flight_search_result"], "hotel_search_result": state["hotel_search_result"], "itinerary_search_result": state["itinerary_search_result"]})
    print("summarized reault: ", response)
    
    return {
        "messages": [AIMessage(content=response.content)],
        "final_response": response.content
    }