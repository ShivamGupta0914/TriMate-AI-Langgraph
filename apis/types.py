from pydantic import BaseModel, Field


class TripPlannerRequest(BaseModel):
    thread_id: str = Field(default = None)
    query: str