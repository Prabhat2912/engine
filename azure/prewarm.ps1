#Requires -Version 5.1
<#
  Pre-warms the API so your first REAL visitor doesn't pay the cold start.
  Run this right before posting on LinkedIn/X, and re-run if the app has
  been idle for a while and you expect a burst.

  What it does:
    1. Polls /health until the container wakes (scale-from-zero).
    2. Fires ONE real analysis with a tiny public sample video. This loads
       TF/FER into memory (1-3 min). Analysis itself may report "no faces" -
       that is FINE, the goal is only to load the model.
    3. Polls /ready until it returns 200 (model loaded) - then you're warm.

  Usage:
    powershell -ExecutionPolicy Bypass -File .\azure\prewarm.ps1 -BaseUrl https://<app>.azurecontainerapps.io
#>
param(
  [Parameter(Mandatory = $true)][string]$BaseUrl,
  [string]$SampleVideoUrl = "https://download.samplelib.com/mp4/sample-5s.mp4",
  [int]$TimeoutMinutes = 15
)

$ErrorActionPreference = "Stop"
$BaseUrl = $BaseUrl.TrimEnd("/")
$deadline = (Get-Date).AddMinutes($TimeoutMinutes)

function Wait-For($name, $url, $wantReady) {
  Write-Host "`n==> Waiting for $name ($url)" -ForegroundColor Cyan
  while ((Get-Date) -lt $deadline) {
    try {
      $r = Invoke-WebRequest -Uri $url -TimeoutSec 30 -UseBasicParsing
      if ($r.StatusCode -eq 200) {
        if (-not $wantReady) { Write-Host "OK: $name is up" -ForegroundColor Green; return }
        $body = $r.Content | ConvertFrom-Json
        if ($body.models_loaded -eq $true -or $body.status -eq "ready") {
          Write-Host "OK: model is loaded, app is warm" -ForegroundColor Green; return
        }
      }
    } catch {
      $code = $_.Exception.Response.StatusCode.value__ 2>$null
      if ($wantReady -and $code -eq 503) { Write-Host "  ... model still loading, waiting 20s" -ForegroundColor Yellow }
      else { Write-Host "  ... not up yet (waking), waiting 20s" -ForegroundColor Yellow }
    }
    Start-Sleep -Seconds 20
  }
  Write-Host "Timed out waiting for $name after $TimeoutMinutes min" -ForegroundColor Red
  exit 1
}

Wait-For "container wake-up" "$BaseUrl/health" $false

Write-Host "`n==> Firing warm-up analysis (loads TF/FER; result itself doesn't matter)" -ForegroundColor Cyan
try {
  $payload = @{ video_url = $SampleVideoUrl } | ConvertTo-Json
  Invoke-RestMethod -Uri "$BaseUrl/analyze-behavior" -Method Post `
    -ContentType "application/json" -Body $payload -TimeoutSec 600 | Out-Null
  Write-Host "Warm-up analysis call finished" -ForegroundColor Green
} catch {
  Write-Host "Warm-up call errored (often just 'no faces' in the sample clip) - continuing to /ready check" -ForegroundColor Yellow
}

Wait-For "model ready" "$BaseUrl/ready" $true

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "WARM. Safe to post." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
