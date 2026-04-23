import io
from fastapi import FastAPI, UploadFile, File, HTTPException
import cv2
import numpy as np

# Use the FaceEngine from our core logic
from src.core.face_model import FaceEngine

app = FastAPI(title="Videntia AI Engine API", description="Micro-service for 512-d vector extraction")

# Load model globally on startup
print("Loading InsightFace Engine...")
engine = FaceEngine()
print("Engine ready!")

@app.post("/extract_vector")
async def extract_vector(file: UploadFile = File(...)):
    """
    Accepts an image upload and returns the 512-d embedding of the first face found.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image.")

    try:
        contents = await file.read()
        # Convert to numpy array
        nparr = np.frombuffer(contents, np.uint8)
        # Decode image
        img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img_bgr is None:
            raise HTTPException(status_code=400, detail="Could not decode image.")

        # Extract faces
        faces = engine.get_faces(img_bgr)
        
        if not faces:
            raise HTTPException(status_code=404, detail="No face detected in the image.")

        # For search, we just take the first face (or highest confidence)
        # InsightFace sorts them typically by size, let's just pick the first one with good confidence
        target_face = None
        for f in faces:
            if f.det_score > 0.6:
                target_face = f
                break
                
        if not target_face:
            raise HTTPException(status_code=404, detail="No face with sufficient confidence detected.")
            
        embedding = engine.extract_vector(target_face)
        
        return {
            "status": "success",
            "embedding": embedding,
            "bbox": target_face.bbox.tolist(),
            "confidence": float(target_face.det_score)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
