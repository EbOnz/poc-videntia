from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.face import SearchResponse
from app.services.search_service import search_faces
import shutil
import os
import random

router = APIRouter()

UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/", response_model=SearchResponse)
async def search_face(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1. Save uploaded file
    file_location = f"{UPLOAD_DIR}/{file.filename}"
    with open(file_location, "wb+") as file_object:
        shutil.copyfileobj(file.file, file_object)
        
    # 2. Extract vector using AI Engine
    # Send image to the local AI Engine Micro-API running on port 8001
    ai_api_url = "http://localhost:8001/extract_vector"
    try:
        import httpx
        with httpx.Client() as client:
            with open(file_location, "rb") as f:
                response = client.post(ai_api_url, files={"file": (file.filename, f, file.content_type)})
            
            if response.status_code == 200:
                data = response.json()
                embedding = data.get("embedding")
            elif response.status_code == 404:
                # Assuming 404 from AI Engine means no face was found
                error_data = response.json() if response.content else {}
                error_msg = error_data.get("detail", "No face detected in the image.")
                raise HTTPException(status_code=400, detail=error_msg)
            else:
                raise HTTPException(status_code=500, detail=f"AI Engine Error: {response.text}")
    except HTTPException:
        # Re-raise HTTPExceptions without wrapping them
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to connect to AI Engine: {str(e)}")
    
    # 3. Search in DB using the actual vector
    matches = search_faces(db=db, embedding=embedding, limit=10, query_image_path=file_location)
    
    return SearchResponse(
        query_image_path=file_location,
        matches=matches
    )
