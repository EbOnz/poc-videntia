import insightface
from insightface.app import FaceAnalysis
import numpy as np

class FaceEngine:
    def __init__(self, name='buffalo_l', root='~/.insightface'):
        """
        Initialize the InsightFace engine with DirectML execution provider for AMD GPUs.
        """
        # We specify DmlExecutionProvider for DirectML (AMD GPU support via ONNXRuntime)
        # Fallback to CPUExecutionProvider if DML is not available
        self.app = FaceAnalysis(
            name=name,
            root=root,
            providers=['DmlExecutionProvider', 'CPUExecutionProvider']
        )
        self.app.prepare(ctx_id=0, det_size=(640, 640))

    def get_faces(self, img_bgr: np.ndarray):
        """
        Extract faces from a BGR image (OpenCV default).
        Returns a list of Face objects (which include .embedding, .bbox, .det_score)
        """
        if img_bgr is None:
            return []
        
        faces = self.app.get(img_bgr)
        return faces

    def extract_vector(self, face):
        """
        Extract the 512-d embedding vector and normalize it.
        InsightFace buffalo_l already normalizes but we can ensure it's standard Python float list.
        """
        embedding = face.embedding
        if embedding is None:
            return None
            
        return embedding.tolist()
