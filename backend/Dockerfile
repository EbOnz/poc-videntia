FROM python:3.13-slim

WORKDIR /workspace

# Install uv for fast dependency resolution
RUN pip install uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies into system environment
RUN uv pip install --system -r pyproject.toml

# Copy application code
COPY app ./app
COPY main.py ./

EXPOSE 8000

# Run the backend server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
