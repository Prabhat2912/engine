# Azure Deployment — Behavioral Analysis API (Student $100 path)

Target: **Azure Container Apps (Consumption)** — scale-to-zero, ~$0 when idle,
2 vCPU / 4Gi per replica so the full TensorFlow + FER stack keeps its accuracy.

**Cost design: $0 of your $100.** The image is built on free GitHub runners and
parked on GHCR (public, free) instead of Azure Container Registry (~$5/mo).
Compute stays inside the monthly free grant
(180k vCPU-s + 360k GiB-s + 2M requests). Expected total Azure spend: ~$0–2.
Your credit sits untouched for the full 12 months (renewable while a student).

> Alternative: `azure/deploy.ps1` uses `az containerapp up`, which auto-creates
> an ACR (~$5/mo). Only use it if you prefer zero GitHub setup and accept the
> registry burn. Everything below is the free GHCR path.

## 0. Student-subscription rules that shape this setup (verified)

| Rule | Consequence for us |
|------|--------------------|
| $100 / 12 months, no card | Can't overspend — exhaustion disables services instead of billing you |
| **Max 1 Container App Environment** per subscription | One env, one app, no "staging" env. Scripts enforce this |
| **No quota increases** allowed | If a region is full we don't fight it — retry in another region (`centralindia` → `eastus` → `westeurope`) |
| 90-day inactivity rule | MS may remove compute idle 90+ days. Demo + occasional use resets it; ping the app once a semester |
| Credit expiry (yours: 04/09/2027) | After expiry/renewal, re-verify. Set a calendar reminder for Aug 2027 |

## 1. Credentials you need (and where to get them)

| # | Credential | Where to get it |
|---|------------|-----------------|
| 1 | Student Microsoft account (already have — your screenshot shows $100 active) | — |
| 2 | `az login` session | Created by the script via browser login. **No secrets to copy** |
| 3 | Subscription selected | `az account list --output table` → `az account set --subscription <id>` (script has an optional field for this) |
| 4 | GitHub account + username | For the public repo + `ghcr.io/<you>/<repo>` image path. Tell the image path to the deploy script |

**Not needed:** service principals, `AZURE_CREDENTIALS`, ACR keys, API keys.
No secret env vars exist — the app takes only plain tunables (section 3).

## 2. Order of operations (your checklist)

```powershell
# 1. CLI once
winget install Microsoft.AzureCLI

# 2. Push THIS repo to a new PUBLIC GitHub repo
#    (private GHCR caps out below our 3-5GB image; public = unlimited + free)
#    The push auto-starts "Build and push to GHCR" (Actions tab). Wait for green (~10-30 min).
#    Image lands at: ghcr.io/<you>/<repo>:latest  (Repo -> Packages to confirm)

# 3. Deploy (no local Docker needed - the image already exists)
#    Edit $Image + names at the top of azure/deploy-ghcr.ps1, then:
powershell -ExecutionPolicy Bypass -File .\azure\deploy-ghcr.ps1

# 4. Verify (first hit may 502 while waking - retry after 60-90s)
curl https://<app>.azurecontainerapps.io/health   # container up
curl https://<app>.azurecontainerapps.io/ready    # 503 until model loaded, 200 after
curl -X POST https://<app>.azurecontainerapps.io/analyze-behavior `
  -H "Content-Type: application/json" `
  -d '{"video_url": "https://example.com/sample-15s.mp4"}'

# 5. BEFORE posting on LinkedIn/X:
powershell -ExecutionPolicy Bypass -File .\azure\prewarm.ps1 -BaseUrl https://<app>.azurecontainerapps.io
```

macOS/Linux/WSL: `azure/deploy-ghcr.sh` (same flow; prewarm via the curl
sequence above if needed).

## 3. Guardrails (live in code, tuned by env vars)

Enforced **before** heavy TF/FER work starts, so a burst can't burn CPU or OOM
the single worker:

| Limit | Default (prod) | Behavior |
|-------|----------------|----------|
| `MAX_VIDEO_SIZE_MB=25` | HEAD pre-check → `413` instantly; streaming abort if no Content-Length | `behavior_engine.py: _download_and_extract_media` |
| `MAX_VIDEO_DURATION_SECONDS=60` | OpenCV metadata probe after download → `ValueError` before inference | `behavior_engine.py: _enforce_duration_limit` |
| `MAX_BATCH_ITEMS=3` | Oversized batches → `413` ("split into smaller batches") | `app.py: analyze_behavior_batch` |
| `FRAME_EXTRACTION_FPS=3` | Fewer frames = less CPU/RAM per video | `behavior_engine.py: __init__` |

Change via Container Apps → app → Revisions → Environment variables
(no rebuild needed, just restarts the revision).

## 4. Endpoints (probe contract)

| Endpoint | Cost | Meaning |
|----------|------|---------|
| `GET /health` | free | Process alive + accuracy info (never loads models) |
| `GET /live` | free | Liveness: process alive. Use for startup + liveness probes |
| `GET /ready` | free | Readiness: **200 only when TF/FER loaded**, 503 while warming |
| `POST /analyze-behavior` | 30–60s | Single video (size/duration guarded) |
| `POST /analyze-behavior-batch` | long | Max 3 items, sequential — prefer single calls from the frontend |

## 5. Demo-day checklist (1500 followers, bursty)

- [ ] Day before: full verify (section 2, step 4) with a real <30s face-visible clip.
- [ ] Keep `maxReplicas: 2` (script default). One worker per replica = one video
      at a time; concurrent uploads queue. Tell viewers "analysis takes ~1 min".
- [ ] Frontend: retry once on 502/503 (wake-up), then show "warming up, retry".
- [ ] Minutes before posting: run `prewarm.ps1` (loads the model so visitor #1
      doesn't wait 1–3 min).
- [ ] If a post goes bigger than expected: `az containerapp update --name
      behavior-api --resource-group rg-behavior-demo --max-replicas 3`
      (default quotas allow this; no ticket needed).

## 6. Cost guardrails

- Portal → **Cost Management → Budgets** on the resource group: email alerts at
  $10 and $30. You'll likely never trip them — they're a seatbelt.
- Check credit monthly: Azure Sponsorships portal
  (https://www.microsoftazuresponsorships.com) or Cost Management.
- Never set `minReplicas >= 1` — warm replicas bill 24/7 and that's the classic
  surprise bill. Cold starts are the price of ~$0; `prewarm.ps1` covers demo day.
- Semester reminder: hit `/health` once if the app sat idle 90 days.
- Done experimenting: `az group delete --name rg-behavior-demo` stops everything.
  GHCR image stays free forever; redeploy anytime with the same script.

## 7. Troubleshooting

| Symptom | Cause → Fix |
|---------|-------------|
| Workflow build fails / runs long | Normal first time (TF ~500MB). 120-min timeout set; re-run — layers cache, retry is faster |
| `Image not found` in deploy script | Workflow hasn't gone green yet, or `$Image` typo. Check repo → Packages |
| Container restarts, exit **137** | OOM past 4Gi → set `$Memory = "8Gi"` in script, re-run (updates revision) |
| First request **502** | Cold start (pull + TF load 1–3 min) → wait 60–90s, retry. Then run prewarm |
| `/ready` stays 503, `/health` 200 | Model still downloading/loading (first boot downloads nothing now — weights are baked — so this should clear in 1–3 min; check logs if longer) |
| `MaxNumberOfGlobalEnvironmentsInSubExceeded` | A second environment exists — student subs allow 1. Delete the extra env, reuse `$EnvName` |
| Region quota/full errors | Change `$Location` to `eastus` or `westeurope`, re-run (can't raise quotas on student) |
| Long videos time out | By design: keep ≤60s. Batch endpoint is sequential — use single calls |

## 8. Files for Azure

- `startup.sh` — entrypoint: `PORT` → `WEBSITES_PORT` → 5000, execs gunicorn.
- `Dockerfile` — pip install → **bakes FER weights** → app code → `startup.sh`.
- `.github/workflows/build-push.yml` — free build + push to GHCR on `main`.
- `azure/deploy-ghcr.ps1` / `deploy-ghcr.sh` — create env + app from GHCR image.
- `azure/deploy.ps1` — $$ alternative via `az containerapp up` (auto-ACR).
- `azure/prewarm.ps1` — wake → load model → confirm `/ready` 200.
- `azure/.env.azure.example` — production defaults reference.
