FROM python:3.10-slim

# Install system dependencies (FFmpeg, OpenCV libs)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsm6 \
    libxext6 \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy and install Python dependencies first (Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Bake FER emotion-model weights into the image so scale-from-zero
# never re-downloads them at runtime (faster cold starts, no egress dependency)
RUN python -c "from fer import FER; FER(mtcnn=False); print('FER weights baked')"

# Copy app code
COPY . .

# Create temp directory
RUN mkdir -p temp

# startup.sh handles PORT (Container Apps targetPort) with WEBSITES_PORT
# fallback (App Service) and execs gunicorn so SIGTERM is honored.
COPY startup.sh /app/startup.sh
RUN chmod +x /app/startup.sh

EXPOSE 5000

# Single worker: FER/TensorFlow peak RSS is 2-3GB; scale horizontally, not vertically.
CMD ["/app/startup.sh"]
