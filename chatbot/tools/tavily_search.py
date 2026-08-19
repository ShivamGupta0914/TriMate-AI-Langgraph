from langchain_core.tools import tool
from langchain_tavily import TavilySearch
from chatbot.config import TAVILY_API_KEY

def tavily_search(query: str) -> str:
    """Search the web for the query"""

    tavily_search = TavilySearch(
        api_key=TAVILY_API_KEY,
        max_results=5,
        topic="general",
        search_depth="advanced",
        include_answer=True,
        include_images=True
    )

    response = tavily_search.invoke(query)
    results = [f"Result {index+1}:\n Title: {result['title']}\n URL: {result['url']}\n Content: {result['content'][: 300]}..." for index, result in enumerate(response['results'])]
    return "\n\n".join(results)