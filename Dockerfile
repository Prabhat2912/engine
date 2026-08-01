FROM python:3.10-slim

# Install system dependencies (FFmpeg, OpenCV libs)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsm6 \
    libxext6 \
    libgl1-mesa-glx \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy and install Python dependencies first (Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy app code
COPY . .

# Create temp directory
RUN mkdir -p temp

# Railway injects PORT env variable automatically
# Use gunicorn with 1 worker to stay within free tier memory
CMD gunicorn app:app --bind 0.0.0.0:${PORT:-5000} --timeout 300 --workers 1
