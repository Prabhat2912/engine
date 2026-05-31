# API Documentation - Behavioral Analysis Microservice

## Base URL

```
http://localhost:5000
```

---

## Authentication

Currently, no authentication is required. For production, implement API key authentication.

---

## Endpoints

### 1. Health Check

Check if the service is running and healthy.

**Endpoint:** `GET /health`

**Request:**

```http
GET /health HTTP/1.1
Host: localhost:5000
```

**Response (200 OK):**

```json
{
  "status": "healthy",
  "service": "Behavioral Analysis API",
  "version": "1.0.0"
}
```

**Example using curl:**

```bash
curl http://localhost:5000/health
```

---

### 2. Analyze Behavior

Analyze non-verbal behavioral patterns from video.

**Endpoint:** `POST /analyze-behavior`

**Headers:**

- `Content-Type: application/json`

**Request Body:**

```json
{
  "video_url": "https://example.com/interview-video.mp4"
}
```

**Parameters:**

| Parameter | Type   | Required | Description                  |
| --------- | ------ | -------- | ---------------------------- |
| video_url | string | Yes      | HTTPS/HTTP URL to video file |

**Response (200 OK):**

```json
{
  "success": true,
  "analysis": {
    "confidence_score": 75.3,
    "nervousness_level": "Medium",
    "detailed_metrics": {
      "visual_analysis": {
        "confidence_percentage": 68.5,
        "nervousness_percentage": 31.5,
        "emotion_distribution": {
          "neutral": 45.2,
          "happy": 23.3,
          "fear": 18.5,
          "surprise": 8.0,
          "sad": 5.0
        },
        "frames_analyzed": 150
      },
      "audio_analysis": {
        "confidence_score": 72.1,
        "jitter": 0.0085,
        "shimmer": 0.042,
        "speech_rate_spm": 135.7,
        "pitch_variation_cv": 28.3,
        "pause_count": 8,
        "average_pause_duration": 0.85
      }
    },
    "stress_events": [
      {
        "timestamp": "0:15",
        "timestamp_seconds": 15.2,
        "emotion": "fear",
        "description": "Fear expression detected"
      },
      {
        "timestamp": "0:32",
        "timestamp_seconds": 32.1,
        "type": "audio",
        "description": "Extended pause (2.3s)"
      }
    ]
  }
}
```

**Response Fields:**

| Field             | Type    | Description                        |
| ----------------- | ------- | ---------------------------------- |
| success           | boolean | Whether analysis succeeded         |
| analysis          | object  | Complete analysis results          |
| confidence_score  | float   | Overall confidence (0-100)         |
| nervousness_level | string  | "Low", "Medium", or "High"         |
| detailed_metrics  | object  | Detailed visual and audio metrics  |
| stress_events     | array   | List of detected stress indicators |

**Error Response (400 Bad Request):**

```json
{
  "success": false,
  "error": "video_url is required"
}
```

**Error Response (500 Internal Server Error):**

```json
{
  "success": false,
  "error": "Failed to download video: Connection timeout",
  "details": "An error occurred during behavioral analysis"
}
```

**Example using curl:**

```bash
curl -X POST http://localhost:5000/analyze-behavior \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://example.com/video.mp4"}'
```

**Example using Python:**

```python
import requests

response = requests.post(
    'http://localhost:5000/analyze-behavior',
    json={'video_url': 'https://example.com/video.mp4'},
    timeout=300
)

result = response.json()
print(f"Confidence: {result['analysis']['confidence_score']}")
```

**Example using JavaScript:**

```javascript
fetch("http://localhost:5000/analyze-behavior", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    video_url: "https://example.com/video.mp4",
  }),
})
  .then((response) => response.json())
  .then((data) => {
    console.log("Confidence:", data.analysis.confidence_score);
    console.log("Nervousness:", data.analysis.nervousness_level);
  })
  .catch((error) => console.error("Error:", error));
```

---

## Response Analysis Guide

### Confidence Score (0-100)

| Range  | Interpretation       | Recommendation                   |
| ------ | -------------------- | -------------------------------- |
| 80-100 | Excellent confidence | Strong candidate performance     |
| 65-79  | Good confidence      | Minor improvements suggested     |
| 50-64  | Fair confidence      | Moderate preparation needed      |
| 35-49  | Low confidence       | Significant preparation required |
| 0-34   | Very low confidence  | Extensive training recommended   |

### Nervousness Level

| Level  | Meaning                                |
| ------ | -------------------------------------- |
| Low    | Candidate appears calm and composed    |
| Medium | Some nervousness, generally manageable |
| High   | Significant stress indicators present  |

### Emotion Distribution

Percentage breakdown of detected facial expressions:

- **happy**: Positive, confident expressions
- **neutral**: Composed, steady demeanor
- **fear**: Anxiety, uncertainty
- **sad**: Disappointment, low energy
- **surprise**: Unexpected reactions
- **disgust**: Discomfort, negative reactions

### Audio Metrics

| Metric                 | Description                    | Ideal Range |
| ---------------------- | ------------------------------ | ----------- |
| jitter                 | Voice frequency stability      | < 0.01      |
| shimmer                | Voice amplitude stability      | < 0.05      |
| speech_rate_spm        | Syllables per minute           | 120-150     |
| pitch_variation_cv     | Voice pitch variability        | 20-35       |
| pause_count            | Number of significant pauses   | < 10        |
| average_pause_duration | Average pause length (seconds) | 0.5-1.0     |

### Stress Events

Each stress event includes:

- **timestamp**: Human-readable time (MM:SS)
- **timestamp_seconds**: Precise time in seconds
- **emotion** (visual) or **type** (audio): Event classification
- **description**: What was detected

---

## Error Codes

| Status Code | Meaning               | Common Causes                   |
| ----------- | --------------------- | ------------------------------- |
| 200         | Success               | Analysis completed successfully |
| 400         | Bad Request           | Missing or invalid video_url    |
| 404         | Not Found             | Invalid endpoint                |
| 500         | Internal Server Error | Video processing failure        |

### Common Error Messages

| Error                              | Cause                   | Solution                         |
| ---------------------------------- | ----------------------- | -------------------------------- |
| "video_url is required"            | Missing parameter       | Include video_url in request     |
| "Invalid video URL format"         | Malformed URL           | Check URL syntax                 |
| "Failed to download video"         | Network/access issue    | Verify URL is accessible         |
| "Video has no audio track"         | Missing audio           | Ensure video contains audio      |
| "No faces detected in video"       | Face detection failed   | Check video quality and framing  |
| "Audio file is empty or corrupted" | Audio processing failed | Verify audio codec compatibility |

---

## Rate Limiting

**Current:** No rate limiting implemented

**Recommended for Production:**

- 10 requests per minute per IP
- 100 requests per hour per API key

---

## Best Practices

### Video Requirements

- **Format:** MP4, AVI, MOV, MKV, WebM
- **Duration:** 30-60 seconds recommended
- **Quality:** 720p or higher
- **Framing:** Clear, frontal face view
- **Lighting:** Well-lit, minimal shadows
- **Audio:** Clear speech, minimal background noise

### API Usage

1. Always check `/health` before making requests
2. Use appropriate timeout values (300+ seconds)
3. Handle errors gracefully
4. Store video URLs securely
5. Implement retry logic for transient failures

### Performance Tips

- Pre-process videos to optimal format
- Use CDN URLs for faster downloads
- Process shorter clips for faster results
- Enable compression for video transfers

---

## Integration Examples

### React Integration

```jsx
import { useState } from "react";

function VideoAnalyzer() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const analyzeVideo = async (videoUrl) => {
    setLoading(true);
    try {
      const response = await fetch("http://localhost:5000/analyze-behavior", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ video_url: videoUrl }),
      });

      const data = await response.json();
      setResult(data.analysis);
    } catch (error) {
      console.error("Analysis failed:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      {loading && <p>Analyzing...</p>}
      {result && (
        <div>
          <h2>Confidence: {result.confidence_score}/100</h2>
          <p>Nervousness: {result.nervousness_level}</p>
        </div>
      )}
    </div>
  );
}
```

### Node.js Backend Integration

```javascript
const axios = require("axios");

async function analyzeInterview(videoUrl) {
  try {
    const response = await axios.post(
      "http://localhost:5000/analyze-behavior",
      { video_url: videoUrl },
      { timeout: 300000 } // 5 minutes
    );

    return response.data.analysis;
  } catch (error) {
    console.error("Analysis failed:", error.message);
    throw error;
  }
}

// Usage
analyzeInterview("https://example.com/video.mp4").then((analysis) => {
  console.log("Confidence:", analysis.confidence_score);
  console.log("Stress events:", analysis.stress_events.length);
});
```

---

## Webhook Support (Future)

Future versions may support webhook callbacks for async processing:

```json
{
  "video_url": "https://example.com/video.mp4",
  "callback_url": "https://your-app.com/webhook",
  "callback_method": "POST"
}
```

---

## Support & Contact

For technical issues or feature requests, please refer to the repository documentation.

**Version:** 1.0.0  
**Last Updated:** December 2025
