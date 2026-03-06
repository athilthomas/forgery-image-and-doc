# Dockerfile for Forgery Detection Flask Application
# =====================================================
# Build: docker build -t forgery-detection:latest .
# Run: docker run -p 5000:5000 -v $(pwd)/data:/app/data forgery-detection:latest

# ============================================================================
# BASE IMAGE
# ============================================================================

FROM python:3.10-slim-bullseye

# Set working directory
WORKDIR /app

# ============================================================================
# ENVIRONMENT VARIABLES
# ============================================================================

# Python environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Application variables
ENV FLASK_APP=app.py \
    FLASK_ENV=production

# ============================================================================
# INSTALL SYSTEM DEPENDENCIES
# ============================================================================

RUN apt-get update && apt-get install -y \
    build-essential \
    libopenblas-dev \
    liblapack-dev \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# ============================================================================
# COPY APPLICATION FILES
# ============================================================================

# Copy requirements first (for better Docker layer caching)
COPY requirements.txt .

# ============================================================================
# INSTALL PYTHON DEPENDENCIES
# ============================================================================

RUN pip install --upgrade pip setuptools wheel && \
    pip install -r requirements.txt

# Copy application code
COPY . .

# ============================================================================
# CREATE NECESSARY DIRECTORIES
# ============================================================================

RUN mkdir -p logs static/uploads && \
    chmod -R 777 static/uploads logs

# ============================================================================
# HEALTH CHECK
# ============================================================================

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:5000/api/health || exit 1

# ============================================================================
# EXPOSE PORT
# ============================================================================

EXPOSE 5000

# ============================================================================
# RUN APPLICATION
# ============================================================================

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "--timeout", "120", "wsgi:app"]
