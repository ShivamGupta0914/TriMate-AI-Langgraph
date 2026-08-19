from typing import Literal
from chatbot.agent.agent import chat_node, flight_node, hotel_node, itinerary_node, summarizer_node
from chatbot.agent.agent_state import AgentState
from chatbot.database.persistence import checkpointer
from langgraph.graph import START, END, StateGraph

Route = Literal[
    "flight_node",
    "hotel_node",
    "__end__",
]

def route_after_chat(state: AgentState) -> Route | list[Route]:
    if state["intent"] == "travel_plan":
        return [
            "flight_node",
            "hotel_node",
        ]

    return "__end__"

def graph_workflow():
    graph = StateGraph(AgentState)

    graph.add_node("chat_node", chat_node)
    graph.add_node("flight_node", flight_node)
    graph.add_node("hotel_node", hotel_node)
    graph.add_node("itinerary_node", itinerary_node)
    graph.add_node("summarizer_node", summarizer_node)

    graph.add_edge(START, "chat_node")
    graph.add_conditional_edges("chat_node", route_after_chat, {
            "flight_node": "flight_node",
            "hotel_node": "hotel_node",
            "__end__": "__end__",
        })

    graph.add_edge(
        ["flight_node", "hotel_node"],
        "itinerary_node",
    )
    graph.add_edge("itinerary_node", "summarizer_node")
    graph.add_edge("summarizer_node", END)

    workflow = graph.compile(checkpointer)
    return workflow

graph = graph_workflow();