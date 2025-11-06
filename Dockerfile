# Python slim base
FROM python:3.11-slim

# System deps (ffmpeg is required by Whisper)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first (better layer caching)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Optionally prefetch Whisper model to reduce first-request latency
# RUN python -c "import whisper; whisper.load_model('base')"

COPY . .

# Render provides PORT; default to 8080 for local
ENV PORT=8080

# Use shell form so $PORT expands on Render
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}"]
