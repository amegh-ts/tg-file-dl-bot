# Use a slim Python image for small footprint (Pi-friendly)
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies if needed (e.g., for speed optimizations)
# RUN apt-get update && apt-get install -y --no-install-recommends gcc python3-dev && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories for volumes
RUN mkdir -p /downloads /session

# Set environment variables defaults
ENV PYTHONUNBUFFERED=1
ENV DOWNLOAD_DIR=/downloads
ENV SESSION_PATH=/session/session

# Command to run the app
CMD ["python", "main.py"]
