#!/bin/sh
set -e

SCRIPT_DIR=$(dirname "$(realpath "$0")")

# $CONFIG_DIR env var set in Dockerfile and .env

echo Using config dir: $CONFIG_DIR

REQUIREMENTS_FILE="$CONFIG_DIR/extra_requirements.txt"
HASH_FILE="$SCRIPT_DIR/.requirements.hash"

# Function to compute the hash of the requirements file
compute_hash() {
    sha256sum "$REQUIREMENTS_FILE" | awk '{ print $1 }'
}

# Check if hash file exists
if [[ -f "$HASH_FILE" ]]; then
    # Get the existing hash from the hash file
    existing_hash=$(cat "$HASH_FILE")
    current_hash=$(compute_hash)

    if [[ "$existing_hash" == "$current_hash" ]]; then
        echo "Extra requirements file is unchanged. No need to install."
    else
        echo "Extra requirements file has changed. Installing dependencies..."
        pip install -r "$REQUIREMENTS_FILE"

        if [[ $? -eq 0 ]]; then
            echo "Installation successful. Updating hash file."
            echo "$current_hash" > "$HASH_FILE"
        else
            echo "Installation failed."
            exit 1
        fi
    fi
else
    echo "Hash file not found. Installing dependencies..."
    pip install -r "$REQUIREMENTS_FILE"

    if [[ $? -eq 0 ]]; then
        echo "Installation successful. Creating hash file."
        current_hash=$(compute_hash)
        echo "$current_hash" > "$HASH_FILE"
    else
        echo "Installation failed."
        exit 1
    fi
fi

python start.py
