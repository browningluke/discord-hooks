FROM python:3.13-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# RUN addgroup -S dhooks && adduser -S dhooks -G dhooks

# Install dependencies
RUN pip install --upgrade pip
RUN apk add  --no-cache ffmpeg

# Setup directories
RUN mkdir -p /hooks/plugins
RUN mkdir -p /data

# Configure environment
ENV IS_DOCKER=TRUE
ENV CONFIG_DIR=/hooks/config

# Configure app
WORKDIR /app
# RUN chown dhooks:dhooks /app

# USER dhooks

# Install requirements as root
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY start.py .
COPY start.sh .
COPY docker-entrypoint.sh .
RUN chmod +x docker-entrypoint.sh
RUN chmod +x start.sh

COPY discord_hooks discord_hooks

ENTRYPOINT [ "/app/docker-entrypoint.sh" ]
CMD [ "/app/start.sh" ]
