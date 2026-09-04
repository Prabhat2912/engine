#!/usr/bin/env bash
# Deploy the Behavioral Analysis API to Azure Container Apps (Consumption).
# macOS/Linux/WSL alternative to deploy.ps1. Cloud build - no local Docker needed.
# See AZURE_DEPLOY.md for the creds walkthrough.
#
# Usage:
#   1. Edit the CONFIG block below.
#   2. chmod +x azure/deploy.sh && ./azure/deploy.sh
set -euo pipefail

# ---------------- CONFIG (edit me) ----------------
SUBSCRIPTION_ID=""              # optional: leave "" for default subscription
RESOURCE_GROUP="rg-behavior-demo"
LOCATION="centralindia"         # or eastus
APP_NAME="behavior-api"
ENV_NAME="cae-behavior-demo"
CPU="2.0"                       # TF+FER needs this; do NOT go below 2.0
MEMORY="4Gi"                    # 4Gi minimum; use 8Gi on exit 137/OOM
MIN_REPLICAS="0"                # scale-to-zero = ~$0 idle (cold start 1-3 min)
MAX_REPLICAS="2"                # burst headroom for demo day
# --------------------------------------------------

echo "==> Checking Azure CLI"
command -v az >/dev/null || { echo "Install Azure CLI: https://aka.ms/installazurecli"; exit 1; }
az extension add --name containerapp --upgrade --only-show-errors >/dev/null

echo "==> Logging in (browser window will open)"
az account show --output none 2>/dev/null || az login --output none
[ -n "$SUBSCRIPTION_ID" ] && az account set --subscription "$SUBSCRIPTION_ID" --output none
echo "Using subscription: $(az account show --query '{name:name, id:id}' --output tsv)"

echo "==> Registering providers + creating resource group"
az provider register --namespace Microsoft.App --output none
az provider register --namespace Microsoft.OperationalInsights --output none
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" --output table

echo "==> Deploying (cloud build from ./source - takes 10-20 min, TF is large)"
az containerapp up \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --location "$LOCATION" \
  --environment "$ENV_NAME" \
  --source . \
  --target-port 5000 \
  --ingress external \
  --cpu "$CPU" \
  --memory "$MEMORY" \
  --min-replicas "$MIN_REPLICAS" \
  --max-replicas "$MAX_REPLICAS" \
  --env-vars FLASK_ENV=production FLASK_DEBUG=False TEMP_DIR=/tmp

FQDN=$(az containerapp show --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" \
  --query "properties.configuration.ingress.fqdn" --output tsv)
echo ""
echo "========================================"
echo "LIVE: https://$FQDN"
echo "========================================"
echo "Verify (first hit may 502 while waking - retry after 60-90s):"
echo "  curl https://$FQDN/health"
