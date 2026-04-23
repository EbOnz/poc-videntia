from pydantic import BaseModel
from typing import List, Optional

class FaceMatchResponse(BaseModel):
    id: int
    file_id: int
    file_path: str
    file_type: str
    thumbnail_path: Optional[str]
    timestamp_sec: float
    confidence_score: Optional[float]
    similarity_score: float
    is_verified: Optional[bool]
    
    class Config:
        from_attributes = True

class SearchResponse(BaseModel):
    query_image_path: str
    matches: List[FaceMatchResponse]

class FeedbackRequest(BaseModel):
    face_event_id: int
    is_verified: bool
