#!/bin/sh
set -e

# Set defaults if not provided
APP_UID=${APP_UID:-1000}
APP_GID=${APP_GID:-1000}
APP_USER=dhooks
APP_GROUP=dhooks

# Check if group exists; if not, create it
if ! getent group "$APP_GID" >/dev/null 2>&1; then
    addgroup -g "$APP_GID" "$APP_GROUP"
else
    APP_GROUP=$(getent group "$APP_GID" | cut -d: -f1)
fi

# Check if user exists; if not, create it
if ! getent passwd "$APP_UID" >/dev/null 2>&1; then
    adduser -u "$APP_UID" -G "$APP_GROUP" -s /bin/sh -D "$APP_USER"
else
    APP_USER=$(getent passwd "$APP_UID" | cut -d: -f1)
fi

# Fix ownership (optional, only if needed)
chown -R "$APP_UID:$APP_GID" /app

# Drop privileges and run the command
exec su "$APP_USER" -c "$*"
