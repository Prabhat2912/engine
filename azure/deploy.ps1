#Requires -Version 5.1
<#
  Deploy the Behavioral Analysis API to Azure Container Apps (Consumption).
  Windows-first. Cloud build via `az containerapp up`, so NO local Docker needed.

  Prereqs: Azure CLI (winget install Microsoft.AzureCLI), an Azure account
  with the $200 free-trial credit. See AZURE_DEPLOY.md for creds walkthrough.

  Usage:
    1. Edit the CONFIG block below (names + region).
    2. powershell -ExecutionPolicy Bypass -File .\azure\deploy.ps1
#>
$ErrorActionPreference = "Stop"

# ---------------- CONFIG (edit me) ----------------
$SubscriptionId = ""            # optional: leave "" to use your default subscription
$ResourceGroup  = "rg-behavior-demo"
$Location       = "centralindia"  # or eastus - pick closest/cheapest for your viewers
$AppName        = "behavior-api"
$EnvName        = "cae-behavior-demo"
$Cpu            = "2.0"           # TF+FER needs this; do NOT go below 2.0
$Memory         = "4Gi"           # 4Gi minimum; use 8Gi if you see exit 137/OOM
$MinReplicas    = "0"             # scale-to-zero = ~$0 when idle (cold start 1-3 min)
$MaxReplicas    = "2"             # burst headroom for LinkedIn demo day
# --------------------------------------------------

function Step($msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }

Step "Checking Azure CLI"
$azVer = az version --output tsv 2>$null
if ($LASTEXITCODE -ne 0) {
  Write-Host "Azure CLI not found. Install: winget install Microsoft.AzureCLI" -ForegroundColor Red
  exit 1
}
az extension add --name containerapp --upgrade --only-show-errors | Out-Null

Step "Logging in (browser window will open)"
az account show --output none 2>$null
if ($LASTEXITCODE -ne 0) { az login --output none }

if ($SubscriptionId -ne "") { az account set --subscription $SubscriptionId --output none }
$sub = az account show --query "{name:name, id:id}" --output tsv
Write-Host "Using subscription: $sub" -ForegroundColor Green

Step "Registering providers + creating resource group"
az provider register --namespace Microsoft.App --output none
az provider register --namespace Microsoft.OperationalInsights --output none
az group create --name $ResourceGroup --location $Location --output table

Step "Deploying (cloud build from ./source - takes 10-20 min, TF is large)"
az containerapp up `
  --name $AppName `
  --resource-group $ResourceGroup `
  --location $Location `
  --environment $EnvName `
  --source . `
  --target-port 5000 `
  --ingress external `
  --cpu $Cpu `
  --memory $Memory `
  --min-replicas $MinReplicas `
  --max-replicas $MaxReplicas `
  --env-vars FLASK_ENV=production FLASK_DEBUG=False TEMP_DIR=/tmp `
    MAX_VIDEO_SIZE_MB=25 MAX_VIDEO_DURATION_SECONDS=60 `
    FRAME_EXTRACTION_FPS=3 MAX_BATCH_ITEMS=3

Step "Reading back the public URL"
$Fqdn = az containerapp show --name $AppName --resource-group $ResourceGroup `
  --query "properties.configuration.ingress.fqdn" --output tsv
Write-Host "`n========================================" -ForegroundColor Green
Write-Host "LIVE: https://$Fqdn" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Green

Write-Host "Verify (first hit may 502 while waking - retry after 60-90s):" -ForegroundColor Yellow
Write-Host "  curl https://$Fqdn/health"
Write-Host '  curl -X POST https://$Fqdn/analyze-behavior -H "Content-Type: application/json" -d "{\"video_url\": \"https://example.com/sample.mp4\"}"'
Write-Host "`nTip: set a budget alert so the LinkedIn burst can't eat your credit:"
Write-Host "  See AZURE_DEPLOY.md -> Cost guardrails" -ForegroundColor Yellow
