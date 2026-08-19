from fastapi import APIRouter

from apis.types import TripPlannerRequest
from apis.controllers.chat_controller import plan_trip


router = APIRouter()


@router.post("/api/v1/trip-planner/chat")
async def trip_planner(request: TripPlannerRequest):
    return await plan_trip(request)