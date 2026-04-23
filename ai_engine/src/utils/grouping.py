import numpy as np
from typing import List, Dict

def compute_cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """
    Compute cosine similarity between two 1D vectors.
    """
    v1 = np.array(vec1)
    v2 = np.array(vec2)
    return float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2)))

def group_faces_in_video(detected_faces: List[Dict], similarity_threshold: float = 0.6) -> List[Dict]:
    """
    Groups and deduplicates faces extracted from a video.
    detected_faces is a list of dictionaries, each containing:
    {
        'timestamp_sec': float,
        'embedding': list[float],
        'bbox': list[float],
        'confidence_score': float,
        'thumbnail_path': str
    }
    
    If two faces are very similar (cosine similarity > threshold) and appear within close temporal proximity
    or just generally in the same video, we might want to keep only the one with the highest confidence score.
    For this PoC, we will group faces that have similarity > threshold across the entire video to keep it simple,
    or we can just do naive grouping.
    
    Returns:
        List of unique faces to be inserted into the database.
    """
    if not detected_faces:
        return []
        
    unique_faces = []
    
    for current_face in detected_faces:
        is_duplicate = False
        
        for unique_face in unique_faces:
            sim = compute_cosine_similarity(current_face['embedding'], unique_face['embedding'])
            if sim > similarity_threshold:
                is_duplicate = True
                
                # If it's a duplicate, we only keep the one with the higher confidence score
                if current_face['confidence_score'] > unique_face['confidence_score']:
                    # Update the unique face with the better one
                    unique_face.update(current_face)
                break
                
        if not is_duplicate:
            unique_faces.append(current_face)
            
    return unique_faces
