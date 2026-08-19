from chatbot.tools.flight_tool import search_flights
from chatbot.tools.tavily_search import tavily_search

tools = [search_flights, tavily_search]