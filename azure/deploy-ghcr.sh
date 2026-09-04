#!/usr/bin/env bash
# GHCR-based deploy (free image path). macOS/Linux/WSL twin of deploy-ghcr.ps1.
# See AZURE_DEPLOY.md. Assumes the GHCR image already exists (workflow ran green).
set -euo pipefail

# ---------------- CONFIG (edit me) ----------------
SUBSCRIPTION_ID=""              # optional: "" = default subscription
RESOURCE_GROUP="rg-behavior-demo"
LOCATION="eastasia"         # proven working (centralindia env quota blocked on student)
APP_NAME="behavior-api"
ENV_NAME="cae-behavior-demo"
IMAGE="ghcr.io/prabhat2912/engine:latest"
CPU="2.0"
MEMORY="4Gi"
MIN_REPLICAS="0"
MAX_REPLICAS="2"
# --------------------------------------------------

case "$IMAGE" in
  *REPLACE_ME*) echo "Edit IMAGE first: ghcr.io/<github-user>/<repo>:latest"; exit 1;;
esac

echo "==> Checking Azure CLI"
command -v az >/dev/null || { echo "Install Azure CLI: https://aka.ms/installazurecli"; exit 1; }
az extension add --name containerapp --upgrade --only-show-errors >/dev/null

echo "==> Logging in (use your student account)"
az account show --output none 2>/dev/null || az login --output none
[ -n "$SUBSCRIPTION_ID" ] && az account set --subscription "$SUBSCRIPTION_ID" --output none
echo "Using subscription: $(az account show --query '{name:name, id:id}' --output tsv)"

echo "==> Resource group"
az provider register --namespace Microsoft.App --output none
az provider register --namespace Microsoft.OperationalInsights --output none
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" --output table

echo "==> Container Apps environment (student subs allow exactly 1)"
az containerapp env create --name "$ENV_NAME" --resource-group "$RESOURCE_GROUP" \
  --location "$LOCATION" --output table

echo "==> App from GHCR image"
az containerapp create --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" \
  --environment "$ENV_NAME" --image "$IMAGE" \
  --target-port 5000 --ingress external \
  --cpu "$CPU" --memory "$MEMORY" \
  --min-replicas "$MIN_REPLICAS" --max-replicas "$MAX_REPLICAS" \
  --env-vars FLASK_ENV=production FLASK_DEBUG=False TEMP_DIR=/tmp \
    MAX_VIDEO_SIZE_MB=25 MAX_VIDEO_DURATION_SECONDS=60 \
    FRAME_EXTRACTION_FPS=3 MAX_BATCH_ITEMS=3 \
  --output table

FQDN=$(az containerapp show --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" \
  --query "properties.configuration.ingress.fqdn" --output tsv)
echo ""
echo "========================================"
echo "LIVE: https://$FQDN"
echo "========================================"
echo "Next: warm it up BEFORE posting: ./azure/prewarm.sh https://$FQDN"
