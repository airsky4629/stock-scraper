#!/bin/bash

set -e

echo "Building Docker image (no cache)..."

docker build --no-cache --platform linux/amd64 \
    -t stock-scaper:1.0.0 \
    -f Dockerfile .

echo "Build completed successfully."
