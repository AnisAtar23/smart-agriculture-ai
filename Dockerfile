# Production Dockerfile for Smart Agriculture AI Assistant Backend
# Works on Hugging Face Spaces (default port 7860), Render, Railway, and Docker hosts.
FROM python:3.11-slim

# System libraries needed by OpenCV headless, Ultralytics YOLO, and XGBoost (libgomp)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Create non-root UID 1000 user (required by Hugging Face Spaces and hardened containers)
RUN useradd -m -u 1000 user

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/tmp \
    DEVICE=cpu \
    YOLO_CONFIG_DIR=/tmp/Ultralytics \
    MPLCONFIGDIR=/tmp/matplotlib \
    HF_HOME=/tmp/huggingface \
    TORCH_HOME=/tmp/torch

# Install Python dependencies with lightweight CPU PyTorch wheels
COPY --chown=user:user backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r backend/requirements.txt

# Copy backend application, data files, and any bundled model weights
COPY --chown=user:user . .

# Ensure runtime-writable directories exist for non-root user (e.g., chat feedback JSONL)
RUN mkdir -p /app/backend/data && chmod -R 775 /app/backend/data

USER user

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD python -c "import os, urllib.request; port = os.environ.get('PORT', '7860'); urllib.request.urlopen(f'http://127.0.0.1:{port}/healthz', timeout=5)" || exit 1

# Run from /app using --app-dir backend so both 'backend/data/...' and 'models/...' paths resolve cleanly
CMD ["sh", "-c", "uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port ${PORT:-7860}"]
