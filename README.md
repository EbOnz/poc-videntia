# Videntia PoC

Proof of Concept for an AI-powered face recognition and search system, utilizing InsightFace with DirectML for high-performance extraction and PostgreSQL (pgvector) for blazing-fast vector similarity search.

## Features

- **High Accuracy AI Engine**: Utilizes InsightFace (Buffalo_L) for face detection and feature extraction.
- **Hardware Acceleration**: Configured for AMD GPUs using DirectML.
- **Fast Search**: Uses `pgvector` extension in PostgreSQL 16 to find the most similar faces in milliseconds.
- **Modern Web UI**: Fast and responsive UI built with Vite, Lit, TailwindCSS 4, and DaisyUI.
- **Feedback Loop**: Users can flag mismatched identities to improve the system.

## Project Structure

- `/ai_engine`: Local Python scripts to ingest photos/videos. This component is run natively on the host to leverage DirectML (AMD GPU).
- `/backend`: FastAPI service that handles web requests and connects to the database.
- `/frontend`: Web application interface.
- `/data`: Shared volume for storing original raw files and extracted thumbnails.

## Setup Instructions

### 1. Database Configuration
The PoC connects to an external PostgreSQL database. You need to provide the connection URL.
1. Copy `.env.sample` to `backend/.env`.
   ```bash
   cp .env.sample backend/.env
   ```
2. Edit `backend/.env` and replace `YOUR_PASSWORD_HERE` with the actual database password.
3. If you run the local `ai_engine` scripts, create `ai_engine/.env` with the same `DATABASE_URL`.

### 2. Running with Docker Compose (Frontend & Backend)
We use Docker to easily spin up the Web Application and API.

1. Make sure Docker is running on your machine.
2. Build and start the containers:
   ```bash
   docker-compose up -d --build
   ```
3. **Access the application**:
   - Web UI: http://localhost:8080
   - API Docs: http://localhost:8000/docs

### 3. Data Ingestion (Running Local AI Engine)
Since the AI engine uses hardware acceleration (DirectML), it should be run directly on the host machine.
1. Install Python 3.10+ (if not already installed).
2. Install dependencies:
   ```bash
   cd ai_engine
   pip install -r requirements.txt
   ```
3. Run the ingest scripts:
   - For photos: `python src/ingest_photos.py`
   - For videos: `python src/ingest_videos.py`