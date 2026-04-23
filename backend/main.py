from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.api import api_router
from app.core.config import settings
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI(title="Videntia PoC API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For PoC, allow all. Change in production.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

data_path = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(data_path, exist_ok=True)
app.mount("/data", StaticFiles(directory=data_path), name="data")

@app.get("/")
def read_root():
    return {"message": "Welcome to Videntia PoC API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
