import os
import sys

# Ensure src is in the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from src.core.database import get_db
from src.core.models import Event, MediaFile, FaceEvent
from src.core.face_model import FaceEngine
from src.utils.media_helper import extract_frames_from_video, crop_and_save_thumbnail
from src.utils.grouping import group_faces_in_video

def process_videos(video_dir: str, thumbnail_dir: str):
    print("Loading Face Engine (InsightFace + DirectML)...")
    engine = FaceEngine()
    print("Face Engine loaded successfully.")

    db: Session = next(get_db())
    
    # Create a generic event for videos ingestion if not exists
    event = db.query(Event).filter_by(name="PoC Initial Videos").first()
    if not event:
        event = Event(name="PoC Initial Videos", description="Initial 10 videos for Videntia PoC")
        db.add(event)
        db.commit()
        db.refresh(event)

    if not os.path.exists(video_dir):
        print(f"Directory {video_dir} does not exist.")
        return

    video_files = [f for f in os.listdir(video_dir) if f.lower().endswith(('.mp4', '.mkv', '.avi', '.mov'))]
    total_files = len(video_files)
    
    print(f"Found {total_files} videos. Starting ingestion...")

    for idx, filename in enumerate(video_files):
        file_path = os.path.join(video_dir, filename)
        print(f"[{idx+1}/{total_files}] Processing video: {filename}")
        
        # We don't get the total duration easily without loading it, but OpenCV can handle it
        media_file = MediaFile(
            event_id=event.id,
            file_path=os.path.abspath(file_path),
            file_type='video',
            file_metadata={"filename": filename}
        )
        db.add(media_file)
        db.commit()
        db.refresh(media_file)
        
        # Extract frames every 1 second
        frames = extract_frames_from_video(file_path, interval_sec=1)
        print(f"  - Extracted {len(frames)} frames for sampling")
        
        detected_faces = []
        
        for frame_idx, timestamp_sec, img in frames:
            faces = engine.get_faces(img)
            
            for face in faces:
                if face.det_score < 0.6:
                    continue
                    
                embedding = engine.extract_vector(face)
                if embedding is None:
                    continue
                    
                bbox = face.bbox.tolist()
                
                # Save thumbnail for this potential face (if deduplicated, it will just use this one)
                thumb_filename = crop_and_save_thumbnail(img, bbox, thumbnail_dir)
                thumb_path = f"/thumbnails/{thumb_filename}" if thumb_filename else None
                
                detected_faces.append({
                    'timestamp_sec': float(timestamp_sec),
                    'embedding': embedding,
                    'bbox': bbox,
                    'confidence_score': float(face.det_score),
                    'thumbnail_path': thumb_path
                })
                
        # Deduplication
        unique_faces = group_faces_in_video(detected_faces, similarity_threshold=0.6)
        print(f"  - Found {len(detected_faces)} total faces -> Reduced to {len(unique_faces)} unique faces after deduplication")
        
        # Save to DB
        for face_data in unique_faces:
            face_event = FaceEvent(
                file_id=media_file.id,
                embedding=face_data['embedding'],
                thumbnail_path=face_data['thumbnail_path'],
                bounding_box=face_data['bbox'],
                timestamp_sec=face_data['timestamp_sec'],
                confidence_score=face_data['confidence_score']
            )
            db.add(face_event)
            
        db.commit()
        print(f"  - Done saving {filename}")
        
    print("Video ingestion completed.")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    videos_path = os.path.join(base_dir, "data", "raw", "videos")
    thumbnails_path = os.path.join(base_dir, "data", "thumbnails")
    
    os.makedirs(videos_path, exist_ok=True)
    os.makedirs(thumbnails_path, exist_ok=True)
    
    process_videos(videos_path, thumbnails_path)
