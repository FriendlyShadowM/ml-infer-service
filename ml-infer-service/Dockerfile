# 1) Small base; switch to CUDA image later if needed
FROM python:3.11-slim

# 2) System deps
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*

# 3) App deps
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4) App code
COPY app ./app

# 5) Non-root (optional good practice)
RUN useradd -m appuser
USER appuser

# 6) Start server
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host=0.0.0.0", "--port=8000", "--workers=1"]
