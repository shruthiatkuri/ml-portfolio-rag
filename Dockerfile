FROM python:3.10-slim

WORKDIR /app

# System packages needed for some Python libraries
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first (cached layer)
COPY requirements.txt ./
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy your application code
COPY app.py ./
COPY data/ ./data/

# Streamlit runs on port 8501
EXPOSE 8501

# Health check (optional but nice for monitoring)
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Launch the actual app — YOUR app.py, on the public address
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]