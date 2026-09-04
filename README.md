# Behavioral Analysis Microservice

A Flask-based microservice for analyzing non-verbal behavioral patterns in video interviews, focusing on facial expressions and audio tone analysis.

## 🎯 Features

- **Facial Expression Recognition (FER)**: Analyzes facial emotions using DeepFace/FER libraries
- **Audio Tone Analysis**: Extracts vocal stress markers (jitter, shimmer, MFCC)
- **Unified Scoring**: Combines visual and audio analysis for confidence and nervousness assessment
- **Stress Event Detection**: Identifies specific timestamps of behavioral stress indicators
- **Optimized Processing**: Handles 30-60 second video clips efficiently

## 🏗️ Architecture

```
behavioral-analysis-service/
│
├── app.py                  # Flask API server with /analyze-behavior endpoint
├── behavior_engine.py      # Core analysis engine (FER + Audio processing)
├── utils.py               # Helper functions and validation
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 📋 Prerequisites

- Python 3.8 - 3.11 (TensorFlow compatibility)
- FFmpeg (for video/audio processing)
- 4GB+ RAM recommended
- Internet connection for downloading videos

## 🚀 Installation

### 1. Install FFmpeg

**Windows:**

```powershell
# Using Chocolatey
choco install ffmpeg

# Or download from: https://ffmpeg.org/download.html
```

**Linux:**

```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**

```bash
brew install ffmpeg
```

### 2. Create Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

**Note**: Installation may take 5-10 minutes due to TensorFlow and deep learning libraries.

## 🎬 Usage

### Starting the Server

```powershell
python app.py
```

The service will start on `http://localhost:5000`

### API Endpoints

#### 1. Health Check

```http
GET /health
```

**Response:**

```json
{
  "status": "healthy",
  "service": "Behavioral Analysis API",
  "version": "1.0.0"
}
```

#### 2. Analyze Behavior

```http
POST /analyze-behavior
Content-Type: application/json

{
  "video_url": "https://example.com/interview-video.mp4"
}
```

**Response:**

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

## 🧠 Analysis Methodology

### Visual Analysis Pipeline

1. **Frame Extraction**: Samples 5-10 frames per second from video
2. **Emotion Detection**: Uses CNN-based models (DeepFace with facial recognition)
3. **Emotion Mapping**:
   - **Confidence Indicators**: Happy, Neutral expressions
   - **Nervousness Indicators**: Fear, Sad, Surprise expressions
4. **Stress Event Detection**: Identifies timestamps with high-confidence nervousness

### Audio Analysis Pipeline

1. **Audio Extraction**: Separates audio track using MoviePy
2. **Feature Extraction**:
   - **MFCCs**: 13 Mel-frequency cepstral coefficients
   - **Jitter**: Frequency variation (vocal instability marker)
   - **Shimmer**: Amplitude variation (stress indicator)
3. **Prosodic Analysis**:
   - Pause detection and duration
   - Speech rate calculation (syllables per minute)
   - Pitch variation analysis
4. **Stress Markers**: Identifies hesitation patterns and vocal tension

### Unified Scoring

- **Confidence Score** (0-100):
  - 60% weight from visual analysis
  - 40% weight from audio analysis
- **Nervousness Level**:
  - Low (<30%), Medium (30-60%), High (>60%)
- **Stress Events**: Combined visual and audio timestamps

## 🔧 Configuration

### Adjusting Frame Rate

In `behavior_engine.py`, modify:

```python
self.frame_interval = 5  # Frames per second (default: 5)
```

### Emotion Confidence Threshold

```python
if entry['confidence'] > 0.5:  # Adjust threshold (default: 0.5)
```

### Pause Detection Sensitivity

```python
if pause_duration > 0.3:  # Minimum pause duration in seconds
```

## 🧪 Testing

### Example Request using curl:

```powershell
curl -X POST http://localhost:5000/analyze-behavior `
  -H "Content-Type: application/json" `
  -d '{\"video_url\": \"https://your-video-url.mp4\"}'
```

### Example Request using Python:

```python
import requests

response = requests.post(
    'http://localhost:5000/analyze-behavior',
    json={'video_url': 'https://example.com/video.mp4'}
)

print(response.json())
```

## ⚠️ Error Handling

The service handles:

- **Invalid URLs**: Returns 400 with error message
- **Corrupted Videos**: Returns 500 with details
- **Silent Audio**: Returns error if no audio track detected
- **No Faces Detected**: Returns error if no faces found in frames
- **Network Issues**: Timeout after 60 seconds for video download

## 📊 Performance Considerations

- **Processing Time**: ~30-45 seconds for a 60-second video
- **Memory Usage**: ~2-3GB during processing
- **Video Size**: Optimized for videos under 100MB
- **Concurrent Requests**: Single-threaded; use gunicorn for production

## 🚀 Production Deployment

> **Deploying to Azure?** See **[AZURE_DEPLOY.md](AZURE_DEPLOY.md)** —
> one-command deploy to Azure Container Apps (Consumption, scale-to-zero)
> via `azure/deploy.ps1`. No local Docker required.

### Using Gunicorn:

```powershell
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app --timeout 300
```

### Environment Variables:

Create a `.env` file:

```env
FLASK_ENV=production
FLASK_DEBUG=False
MAX_VIDEO_SIZE_MB=100
TEMP_DIR=/tmp/behavioral-analysis
```

## 🛠️ Troubleshooting

### Issue: "No module named 'tensorflow'"

**Solution**: Ensure Python version is 3.8-3.11

```powershell
python --version
pip install tensorflow==2.16.1
```

### Issue: "FFmpeg not found"

**Solution**: Install FFmpeg and add to PATH

```powershell
ffmpeg -version
```

### Issue: "Face detection fails"

**Solution**: Check video quality and lighting. Increase frame sampling rate.

### Issue: "Audio analysis returns zeros"

**Solution**: Verify audio track exists and is not corrupted:

```python
from moviepy.editor import VideoFileClip
clip = VideoFileClip('video.mp4')
print(clip.audio)  # Should not be None
```

## 📚 Technical References

- **DeepFace**: https://github.com/serengil/deepface
- **FER**: https://github.com/justinshenk/fer
- **Librosa**: https://librosa.org/doc/latest/index.html
- **Praat Parselmouth**: https://parselmouth.readthedocs.io/

## 🔮 Future Enhancements

- [ ] Real-time video stream analysis
- [ ] Multi-language speech analysis
- [ ] Eye tracking and gaze detection
- [ ] Body posture analysis
- [ ] Comparative benchmarking against interview standards
- [ ] WebSocket support for progress updates
- [ ] GPU acceleration for faster processing

## 📄 License

MIT License - See LICENSE file for details

## 👨‍💻 Author

AI Engineer specializing in Computer Vision and Speech Signal Processing

---

**Note**: This service is designed for behavioral analysis in interview contexts. Ensure compliance with privacy regulations and obtain proper consent before analyzing personal video data.
