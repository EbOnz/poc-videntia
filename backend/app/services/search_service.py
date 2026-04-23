from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import FaceEvent, MediaFile, SearchLog

def search_faces(db: Session, embedding: list[float], limit: int = 10, user_id: str = None, query_image_path: str = None):
    # Vector cosine ops using pgvector
    # smaller distance = higher similarity
    query = (
        select(FaceEvent, MediaFile, FaceEvent.embedding.cosine_distance(embedding).label("distance"))
        .join(MediaFile, FaceEvent.file_id == MediaFile.id)
        .order_by("distance")
        .limit(limit)
    )
    
    results = db.execute(query).all()
    
    matches = []
    for face_event, media_file, distance in results:
        similarity_score = 1.0 - distance # rough similarity from cosine distance
        
        # Log the search
        log = SearchLog(
            user_id=user_id,
            query_image_path=query_image_path,
            matched_face_id=face_event.id,
            similarity_score=similarity_score
        )
        db.add(log)
        
        matches.append({
            "id": face_event.id,
            "file_id": media_file.id,
            "file_path": media_file.file_path,
            "file_type": media_file.file_type,
            "thumbnail_path": face_event.thumbnail_path,
            "timestamp_sec": face_event.timestamp_sec,
            "confidence_score": face_event.confidence_score,
            "similarity_score": similarity_score,
            "is_verified": face_event.is_verified,
        })
        
    db.commit()
    return matches

def update_feedback(db: Session, face_event_id: int, is_verified: bool):
    face_event = db.query(FaceEvent).filter(FaceEvent.id == face_event_id).first()
    if face_event:
        face_event.is_verified = is_verified
        db.commit()
        return True
    return False
