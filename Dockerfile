# Use official Python image
FROM python:3.11-slim

# Create a non-root user with home directory
RUN groupadd -r appuser && useradd -r -g appuser -m -d /home/appuser appuser

# Accept build argument for HuggingFace token
#ARG HUGGINGFACE_HUB_TOKEN
# ARG INTERNAL_TOKEN_ENV
# ARG INTERNAL_TOKEN_VALUE
# ARG FIREBASE_CREDENTIALS_PATH
# ARG GOOGLE_APPLICATION_CREDENTIALS
# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y git ffmpeg libsndfile1 curl && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt ./
RUN pip install --upgrade pip && \
    pip install --no-cache-dir torch==2.4.1 torchvision==0.19.1 torchaudio==2.4.1 --index-url https://download.pytorch.org/whl/cu124 && \
    pip install --no-cache-dir -r requirements.txt

# Copy the rest of the code
COPY . .

# Make .env available if present
COPY .env .env

# Change ownership of the app directory and home directory to the appuser
RUN chown -R appuser:appuser /app /home/appuser

# Expose ports for app.py and websocket_server.py
EXPOSE 8000 8765

# Switch to non-root user
USER appuser

# Set environment variables for runtime

#ENV HUGGINGFACE_HUB_TOKEN=$HUGGINGFACE_HUB_TOKEN
#ENV INTERNAL_TOKEN_ENV=$INTERNAL_TOKEN_ENV
#ENV INTERNAL_TOKEN_VALUE=$INTERNAL_TOKEN_VALUE
#ENV FIREBASE_CREDENTIALS_PATH=$FIREBASE_CREDENTIALS_PATH
#ENV GOOGLE_APPLICATION_CREDENTIALS=$GOOGLE_APPLICATION_CREDENTIALS


# Start both app.py and websocket_server.py in parallel
CMD ["sh", "-c", "python app.py & python websocket_server.py & wait"]
