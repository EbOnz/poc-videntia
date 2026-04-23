import os
import sys

# Ensure src is in the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from src.core.database import get_db
from src.core.models import Event, MediaFile, FaceEvent
from src.core.face_model import FaceEngine
from src.utils.media_helper import load_and_resize_image, crop_and_save_thumbnail

def process_photos(photo_dir: str, thumbnail_dir: str):
    print("Loading Face Engine (InsightFace + DirectML)...")
    engine = FaceEngine()
    print("Face Engine loaded successfully.")

    db: Session = next(get_db())
    
    # Create a generic event for photos ingestion if not exists
    event = db.query(Event).filter_by(name="PoC Initial Photos").first()
    if not event:
        event = Event(name="PoC Initial Photos", description="Initial 100 photos for Videntia PoC")
        db.add(event)
        db.commit()
        db.refresh(event)

    if not os.path.exists(photo_dir):
        print(f"Directory {photo_dir} does not exist.")
        return

    # Count for progress
    photo_files = [f for f in os.listdir(photo_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    total_files = len(photo_files)
    
    print(f"Found {total_files} photos. Starting ingestion...")

    for idx, filename in enumerate(photo_files):
        file_path = os.path.join(photo_dir, filename)
        
        # Load and resize image
        img = load_and_resize_image(file_path)
        if img is None:
            print(f"[{idx+1}/{total_files}] Failed to load {filename}")
            continue
            
        # Create MediaFile record
        media_file = MediaFile(
            event_id=event.id,
            file_path=os.path.abspath(file_path),
            file_type='photo',
            file_metadata={"resolution": f"{img.shape[1]}x{img.shape[0]}"}
        )
        db.add(media_file)
        db.commit()
        db.refresh(media_file)
        
        # Get faces
        faces = engine.get_faces(img)
        
        face_count = 0
        for face in faces:
            # Filter by confidence
            if face.det_score < 0.6:
                continue
                
            embedding = engine.extract_vector(face)
            if embedding is None:
                continue
                
            bbox = face.bbox.tolist()
            
            # Create thumbnail
            thumb_filename = crop_and_save_thumbnail(img, bbox, thumbnail_dir)
            if thumb_filename:
                thumb_path = f"/thumbnails/{thumb_filename}" # Web relative path
            else:
                thumb_path = None
                
            # Create FaceEvent record
            face_event = FaceEvent(
                file_id=media_file.id,
                embedding=embedding,
                thumbnail_path=thumb_path,
                bounding_box=bbox,
                timestamp_sec=0.0,
                confidence_score=float(face.det_score)
            )
            db.add(face_event)
            face_count += 1
            
        db.commit()
        print(f"[{idx+1}/{total_files}] Processed {filename} - Found {face_count} face(s)")
        
    print("Photo ingestion completed.")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    photos_path = os.path.join(base_dir, "data", "raw", "photos")
    thumbnails_path = os.path.join(base_dir, "data", "thumbnails")
    
    # ensure directories exist
    os.makedirs(photos_path, exist_ok=True)
    os.makedirs(thumbnails_path, exist_ok=True)
    
    process_photos(photos_path, thumbnails_path)
