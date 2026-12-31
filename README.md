# Behavioral Analysis Engine

A Python/Flask research microservice that extracts facial-expression and speech features from recorded interview clips. It is the companion service for [AI Mock Interview](https://github.com/Prabhat2912/ai-mock-interview); the web application and the analysis runtime are separate projects.

> Experimental signals, not a measure of a person's actual emotions, confidence, employability or mental state. The aggregate scores are heuristics and have not been validated against a representative labeled dataset.

## Pipeline

```mermaid
flowchart TD
  A[Video URL] --> B[Validate and download within size limits]
  B --> C[Sample video frames]
  B --> D[Extract audio with MoviePy]
  C --> E[FER / OpenCV expression estimates]
  D --> F[Librosa and Praat speech features]
  E --> G[Aggregate heuristic metrics]
  F --> G
  G --> H[JSON response]
```

The visual pipeline samples frames and aggregates expression labels. The audio pipeline extracts features such as pitch variation, pauses, jitter, shimmer and speech-rate estimates. The response includes detailed metrics, heuristic confidence/nervousness summaries and timestamps for detected signals.

## Run locally

Python 3.10 matches the container runtime. FFmpeg and sufficient memory for TensorFlow are required.

```bash
git clone https://github.com/Prabhat2912/engine.git
cd engine
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

On Windows PowerShell activate with `..venvScriptsActivate.ps1`, and install FFmpeg so it is available on PATH.

Alternatively, build the provided container:

```bash
docker build -t behavior-engine .
docker run --rm -p 5000:5000 behavior-engine
```

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Health report |
| GET | `/live` | Liveness probe |
| GET | `/ready` | Readiness probe |
| POST | `/analyze-behavior` | Analyze one video URL |
| POST | `/analyze-behavior-batch` | Analyze a batch; request implementation in [app.py](app.py) |

```bash
curl http://localhost:5000/health
curl -X POST http://localhost:5000/analyze-behavior \
  -H 'Content-Type: application/json' \
  -d '{"video_url":"https://example.com/consented-test-clip.mp4"}'
```

Replace the placeholder with a short, controlled test clip you own or have consent to use. The analysis endpoint returns JSON containing success/error status and analysis results when processing succeeds.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `MAX_VIDEO_SIZE_MB` | 25 | Maximum video download size |
| `MAX_VIDEO_DURATION_SECONDS` | 60 | Maximum clip duration |
| `MAX_BATCH_ITEMS` | 5 | Batch request cap |
| `FRAME_EXTRACTION_FPS` | 5 | Frame sampling rate |
| `FLASK_ENV` | development | Configuration selection |

For Azure Container Apps and GHCR deployment instructions, see [AZURE_DEPLOY.md](AZURE_DEPLOY.md).

## Repository map

- [app.py](app.py): Flask API, request limits and health probes.
- [behavior_engine.py](behavior_engine.py): video, expression and audio analysis.
- [utils.py](utils.py): helper functions and validation.
- [Dockerfile](Dockerfile): Python 3.10 image with FFmpeg and preloaded FER weights.
- [test_api.py](test_api.py): API and utility tests.

## Testing

```bash
pip install pytest
python -m pytest test_api.py -v
```

These tests exercise API validation, health and utility behavior. They do not validate emotion inference or real-world accuracy. Model accuracy values reported by the code use simulated/estimated examples, not independent evaluation. GPU/CPU, memory and processing time depend on the clip and environment; no verified benchmark is claimed.

## Responsible use

Use consented or synthetic recordings only. Do not treat facial expressions, speech patterns or pauses as reliable indicators of a person's capability or internal state. Do not use outputs for hiring, screening or other consequential decisions. Run the URL-fetching service in a controlled environment with an explicit trusted media-source policy and appropriate access controls, retention and deletion.
