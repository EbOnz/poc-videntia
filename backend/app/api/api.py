from fastapi import APIRouter
from app.api.endpoints import search, feedback

api_router = APIRouter()
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["feedback"])
