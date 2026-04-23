import os
import cv2
import uuid
import numpy as np
from typing import List, Tuple

def ensure_dir(directory: str):
    if not os.path.exists(directory):
        os.makedirs(directory)

def load_and_resize_image(image_path: str, max_size: int = 1920) -> cv2.typing.MatLike:
    """
    Load an image and resize if it's larger than max_size to prevent memory issues.
    """
    img = cv2.imread(image_path)
    if img is None:
        return None
    
    h, w = img.shape[:2]
    if max(h, w) > max_size:
        scale = max_size / max(h, w)
        img = cv2.resize(img, (int(w * scale), int(h * scale)))
        
    return img

def extract_frames_from_video(video_path: str, interval_sec: int = 1) -> List[Tuple[int, float, cv2.typing.MatLike]]:
    """
    Extract frames from a video every `interval_sec` seconds.
    Returns a list of tuples: (frame_index, timestamp_sec, image_bgr)
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return []

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps == 0 or fps is None:
        fps = 30.0 # fallback

    frame_interval = int(round(fps * interval_sec))
    frames = []
    
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        if frame_idx % frame_interval == 0:
            timestamp_sec = frame_idx / fps
            frames.append((frame_idx, timestamp_sec, frame))
            
        frame_idx += 1
        
    cap.release()
    return frames

def crop_and_save_thumbnail(img: cv2.typing.MatLike, bbox: np.ndarray, save_dir: str, margin: float = 0.2) -> str:
    """
    Crop face from image using bounding box, add margin, resize to 200x200 and save.
    Returns the relative path to the saved thumbnail.
    """
    ensure_dir(save_dir)
    
    h, w = img.shape[:2]
    x1, y1, x2, y2 = bbox
    
    # Add margin
    face_w = x2 - x1
    face_h = y2 - y1
    
    margin_x = face_w * margin
    margin_y = face_h * margin
    
    nx1 = max(0, int(x1 - margin_x))
    ny1 = max(0, int(y1 - margin_y))
    nx2 = min(w, int(x2 + margin_x))
    ny2 = min(h, int(y2 + margin_y))
    
    cropped = img[ny1:ny2, nx1:nx2]
    
    if cropped.size == 0:
        return None
        
    # Resize to 200x200
    thumbnail = cv2.resize(cropped, (200, 200))
    
    filename = f"{uuid.uuid4().hex}.jpg"
    filepath = os.path.join(save_dir, filename)
    cv2.imwrite(filepath, thumbnail)
    
    return filename
