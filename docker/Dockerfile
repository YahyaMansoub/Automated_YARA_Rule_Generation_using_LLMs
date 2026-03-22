# Dockerfile for YARA Rule Generation Research Environment
# Base: Python 3.11 slim (Debian-based, smaller than full image)

FROM python:3.11-slim

LABEL maintainer="KABLY Malak, MANSOUB Yahya"
LABEL description="Academic malware analysis environment for YARA rule generation"

# Set working directory
WORKDIR /app

# Install system dependencies
# - YARA CLI for rule validation
# - Build tools for Python packages (gcc, make)
# - libmagic for file type detection (used by some analysis tools)
RUN apt-get update && apt-get install -y --no-install-recommends \
    yara \
    gcc \
    g++ \
    make \
    libmagic1 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Copy Python requirements and install
COPY docker/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r /app/requirements.txt

# Set Python to run in unbuffered mode (better for logging)
ENV PYTHONUNBUFFERED=1

# Set PYTHONPATH to include src directory
ENV PYTHONPATH=/app:$PYTHONPATH

# Expose Jupyter port
EXPOSE 8888

# Expose port for future API services
EXPOSE 5000

# Copy startup script
COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh

# Default command: run startup script
CMD ["/app/start.sh"]
