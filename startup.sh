#!/bin/sh
# Azure-ready startup: proper signal handling (exec) + PORT compatibility.
# - Azure Container Apps: ingress routes to targetPort (we set 5000), PORT unset -> default 5000.
# - Azure App Service (if ever used): injects WEBSITES_PORT -> respected as fallback.
set -e

PORT="${PORT:-${WEBSITES_PORT:-5000}}"
mkdir -p "${TEMP_DIR:-temp}"

echo "Starting Behavioral Analysis API on 0.0.0.0:${PORT} (workers=1, timeout=280s)"
exec gunicorn app:app \
  --bind "0.0.0.0:${PORT}" \
  --workers 1 \
  --timeout 280 \
  --graceful-timeout 30 \
  --access-logfile - \
  --error-logfile -
