from typing import Annotated, TypedDict, Literal
from pydantic import Field, BaseModel
import operator
from langchain_core.messages import AnyMessage

class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]

    query: str

    intent: str

    boarding_city: str | None
    destination_city: str | None
    number_of_days: str | None
    
    flight_search_result: str
    hotel_search_result: str
    itinerary_search_result: str
    
    final_response: str

class ChatNodeResponse(BaseModel):
    message: str = Field(
        description="Message to send to the user."
    )

    intent: Literal["general", "travel_plan"] = Field(
        description="Intent of the user's request. It will be travel_plan only if boarding_city, destination_city and number_of_days is provided."
    )

    boarding_city: str | None = Field(
        default=None,
        description="Departure/boarding city."
    )

    destination_city: str | None = Field(
        default=None,
        description="Destination city."
    )

    number_of_days: int | None = Field(
        default=None,
        description="Number of days for the trip."
    )