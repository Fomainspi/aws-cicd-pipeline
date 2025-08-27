#!/usr/bin/env bash
set -euo pipefail

IMAGE="${1:-}"
if [ -z "$IMAGE" ]; then
  echo "Usage: remote_deploy.sh <image:tag>"
  exit 1
fi

CONTAINER_NAME="flask-api"

echo "[EC2] Pulling image: $IMAGE"
sudo docker pull "$IMAGE"

echo "[EC2] Stopping old container (if any)"
sudo docker rm -f "$CONTAINER_NAME" || true

echo "[EC2] Starting new container"
sudo docker run -d --name "$CONTAINER_NAME" -p 80:5000 --restart unless-stopped "$IMAGE"

echo "[EC2] Done. Container is running on port 80."
