#Requires -Version 5.1
<#
  Deploy the Behavioral Analysis API to Azure Container Apps (Consumption)
  using the FREE image path: GitHub Actions builds -> GHCR (public, $0).
  No Azure Container Registry is created, so ~$0 of credit is spent.

  Order of operations:
    1. Push this repo to a PUBLIC GitHub repo (private GHCR has size caps
       this 3-5GB image exceeds; public images are unlimited + free).
    2. Run the "Build and push to GHCR" workflow once (Actions tab ->
       Run workflow, or just push to main). Wait for green.
    3. Edit the CONFIG block below (esp. $Image) and run this script.

  Prereqs: Azure CLI (winget install Microsoft.AzureCLI), student subscription.
  See AZURE_DEPLOY.md for the full walkthrough.
#>
$ErrorActionPreference = "Stop"

# ---------------- CONFIG (edit me) ----------------
$SubscriptionId = ""              # optional: "" = default subscription
$ResourceGroup  = "rg-behavior-demo"
$Location       = "eastasia"  # proven working. Student policy also allows centralindia/uaenorth/koreacentral, but centralindia env quota is blocked
$AppName        = "behavior-api"
$EnvName        = "cae-behavior-demo"
# After the workflow runs: https://github.com/Prabhat2912/engine/pkgs/container/engine
$Image          = "ghcr.io/prabhat2912/engine:latest"
$Cpu            = "2.0"           # TF+FER needs this; do NOT go below 2.0
$Memory         = "4Gi"           # 4Gi minimum; use 8Gi if you see exit 137/OOM
$MinReplicas    = "0"             # scale-to-zero = ~$0 idle (cold start 1-3 min)
$MaxReplicas    = "2"             # burst headroom for LinkedIn demo day
# --------------------------------------------------

function Step($msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }

if ($Image -match "REPLACE_ME") {
  Write-Host "Edit `$Image in this script first: ghcr.io/<github-user>/<repo>:latest" -ForegroundColor Red
  Write-Host "Find it at: github.com/<you>/<repo> -> Packages" -ForegroundColor Yellow
  exit 1
}

Step "Checking Azure CLI"
az version --output none 2>$null
if ($LASTEXITCODE -ne 0) {
  Write-Host "Azure CLI not found. Install: winget install Microsoft.AzureCLI" -ForegroundColor Red
  exit 1
}
az extension add --name containerapp --upgrade --only-show-errors | Out-Null

Step "Logging in (browser window will open - use your student account)"
az account show --output none 2>$null
if ($LASTEXITCODE -ne 0) { az login --output none }

if ($SubscriptionId -ne "") { az account set --subscription $SubscriptionId --output none }
Write-Host ("Using subscription: " + (az account show --query "{name:name, id:id}" --output tsv)) -ForegroundColor Green

Step "Registering providers + creating resource group"
az provider register --namespace Microsoft.App --output none
az provider register --namespace Microsoft.OperationalInsights --output none
az group create --name $ResourceGroup --location $Location --output table

Step "Creating Container Apps environment (student subs allow exactly 1)"
az containerapp env create --name $EnvName --resource-group $ResourceGroup `
  --location $Location --output table

Step "Creating app from GHCR image (public, no registry secret needed)"
az containerapp create --name $AppName --resource-group $ResourceGroup `
  --environment $EnvName --image $Image `
  --target-port 5000 --ingress external `
  --cpu $Cpu --memory $Memory `
  --min-replicas $MinReplicas --max-replicas $MaxReplicas `
  --env-vars FLASK_ENV=production FLASK_DEBUG=False TEMP_DIR=/tmp `
    MAX_VIDEO_SIZE_MB=25 MAX_VIDEO_DURATION_SECONDS=60 `
    FRAME_EXTRACTION_FPS=3 MAX_BATCH_ITEMS=3 `
  --output table

Step "Reading back the public URL"
$Fqdn = az containerapp show --name $AppName --resource-group $ResourceGroup `
  --query "properties.configuration.ingress.fqdn" --output tsv
Write-Host "`n========================================" -ForegroundColor Green
Write-Host "LIVE: https://$Fqdn" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Green

Write-Host "Next: warm it up BEFORE posting (cold start is 1-3 min):" -ForegroundColor Yellow
Write-Host "  powershell -ExecutionPolicy Bypass -File .\azure\prewarm.ps1 -BaseUrl https://$Fqdn"
