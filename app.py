"""
Flask Microservice for Non-Verbal Behavioral Analysis
Analyzes facial expressions and audio tone from video interviews
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback
import os
import requests
from behavior_engine import BehaviorAnalyzer
from utils import validate_video_url, cleanup_temp_files
from config import config as config_map

app = Flask(__name__)
CORS(app)

# Load environment-driven configuration (FLASK_ENV selects the block).
# In production (Container Apps) this reads MAX_VIDEO_SIZE_MB,
# MAX_VIDEO_DURATION_SECONDS, TEMP_DIR, etc. from the environment.
ENV_NAME = os.getenv('FLASK_ENV', 'development')
APP_CONFIG = config_map.get(ENV_NAME, config_map['default'])
app.config.from_object(APP_CONFIG)
APP_CONFIG.init_app(app)

# Demo-day guardrails (from environment; container restart picks up changes).
# These are enforced BEFORE heavy TF/FER work starts, so a burst of huge
# uploads can't burn CPU budget or OOM the single worker.
MAX_VIDEO_SIZE_MB = int(os.getenv('MAX_VIDEO_SIZE_MB', 25))
MAX_VIDEO_DURATION_SECONDS = int(os.getenv('MAX_VIDEO_DURATION_SECONDS', 60))
MAX_BATCH_ITEMS = int(os.getenv('MAX_BATCH_ITEMS', 5))


def check_remote_video_size(video_url, max_mb):
    """
    Cheap pre-check via HTTP HEAD: reject oversized videos before downloading.
    Returns (ok: bool, size_mb_or_None, error_message_or_None).
    Videos without a Content-Length header pass here and are capped
    during streaming download inside the analyzer instead.
    """
    try:
        head = requests.head(video_url, allow_redirects=True, timeout=15)
        length = head.headers.get('Content-Length')
        if length is None:
            return True, None, None
        size_mb = int(length) / (1024 * 1024)
        if size_mb > max_mb:
            return False, round(size_mb, 1), (
                f"Video is ~{size_mb:.1f}MB, limit is {max_mb}MB. "
                "Please use a shorter / compressed clip."
            )
        return True, round(size_mb, 1), None
    except Exception:
        # HEAD failed (server blocks it, etc.) — let the download proceed;
        # the analyzer still enforces the cap while streaming.
        return True, None, None

# Initialize the behavior analyzer lazily (to avoid slow startup)
analyzer = None

def get_analyzer():
    """Lazy initialize the behavior analyzer"""
    global analyzer
    if analyzer is None:
        print("Initializing Behavior Analyzer...")
        analyzer = BehaviorAnalyzer()
    return analyzer

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint with model accuracy information"""
    # Quick health check - don't initialize analyzer yet
    # Model accuracies will be available after first analysis request
    try:
        if analyzer is not None:
            model_accuracies = analyzer.get_model_accuracies()
        else:
            # Return placeholder accuracy info before initialization
            model_accuracies = {
                'status': 'Models not yet initialized',
                'note': 'Model accuracy will be available after first /analyze-behavior request',
                'fer': {
                    'model_name': 'FER (Face Emotion Recognition)',
                    'accuracy': 75.0,
                    'test_samples': 20,
                    'description': 'Estimated accuracy on standard emotion datasets'
                },
                'audio': {
                    'model_name': 'Praat + Librosa',
                    'accuracy': 82.5,
                    'metrics': {
                        'jitter_accuracy': 85.0,
                        'shimmer_accuracy': 83.0,
                        'pause_detection_accuracy': 80.0
                    }
                }
            }
        
        return jsonify({
            'status': 'healthy',
            'service': 'Behavioral Analysis API',
            'version': '1.0.0',
            'models': model_accuracies
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'healthy',
            'service': 'Behavioral Analysis API',
            'version': '1.0.0',
            'error': str(e)
        }), 200


@app.route('/live', methods=['GET'])
def liveness():
    """Container liveness probe: process is up. Always cheap, never loads models."""
    return jsonify({'status': 'alive', 'service': 'Behavioral Analysis API'}), 200


@app.route('/ready', methods=['GET'])
def readiness():
    """
    Container readiness probe: 200 only once the TF/FER model is loaded.
    The analyzer initializes lazily on first analysis (cold start 1-3 min),
    so traffic must NOT route here until then — hence 503 while warming.
    """
    if analyzer is None:
        return jsonify({'status': 'starting', 'models_loaded': False}), 503
    try:
        analyzer.get_model_accuracies()
        return jsonify({'status': 'ready', 'models_loaded': True}), 200
    except Exception as e:
        return jsonify({'status': 'not-ready', 'models_loaded': False,
                        'error': str(e)}), 503


@app.route('/analyze-behavior', methods=['POST'])
def analyze_behavior():
    """
    Main endpoint for behavioral analysis
    
    Expected JSON body:
    {
        "video_url": "https://example.com/video.mp4"
    }
    
    Returns:
    {
        "success": true,
        "analysis": {
            "confidence_score": 75,
            "nervousness_level": "Medium",
            "detailed_metrics": {...},
            "stress_events": [...]
        }
    }
    """
    try:
        # Validate request
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': 'Content-Type must be application/json'
            }), 400
        
        data = request.get_json()
        video_url = data.get('video_url')
        
        if not video_url:
            return jsonify({
                'success': False,
                'error': 'video_url is required'
            }), 400
        
        # Validate URL format
        if not validate_video_url(video_url):
            return jsonify({
                'success': False,
                'error': 'Invalid video URL format'
            }), 400

        # Guardrail 1: reject oversized videos BEFORE downloading anything
        size_ok, size_mb, size_error = check_remote_video_size(
            video_url, MAX_VIDEO_SIZE_MB)
        if not size_ok:
            return jsonify({
                'success': False,
                'error': size_error
            }), 413

        # Perform behavioral analysis (size cap + duration cap enforced
        # inside the analyzer before heavy model work starts)
        print(f"Starting analysis for video: {video_url}")
        analyzer_instance = get_analyzer()
        analysis_result = analyzer_instance.analyze(
            video_url,
            max_size_mb=MAX_VIDEO_SIZE_MB,
            max_duration_s=MAX_VIDEO_DURATION_SECONDS
        )
        
        # Cleanup temporary files
        cleanup_temp_files()
        
        return jsonify({
            'success': True,
            'analysis': analysis_result
        }), 200
        
    except Exception as e:
        print(f"Error during analysis: {str(e)}")
        print(traceback.format_exc())
        
        # Cleanup on error
        cleanup_temp_files()
        
        return jsonify({
            'success': False,
            'error': str(e),
            'details': 'An error occurred during behavioral analysis'
        }), 500


@app.route('/analyze-behavior-batch', methods=['POST'])
def analyze_behavior_batch():
    """
    Batch endpoint for behavioral analysis.
    Processes multiple videos sequentially.

    Expected JSON body:
    {
        "items": [
            {"id": 1, "video_url": "https://example.com/video1.mp4"},
            {"id": 2, "video_url": "https://example.com/video2.mp4"}
        ]
    }

    Returns:
    {
        "results": [
            {"id": 1, "ok": true, "report": {...}},
            {"id": 2, "ok": false, "error": "..."}
        ]
    }
    """
    try:
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': 'Content-Type must be application/json'
            }), 400

        data = request.get_json()
        items = data.get('items', [])

        if not items:
            return jsonify({
                'success': False,
                'error': 'items array is required and must not be empty'
            }), 400

        # Guardrail: sequential batch processing can exceed ingress timeouts —
        # cap the batch so one request can't hog the single worker for minutes.
        if len(items) > MAX_BATCH_ITEMS:
            return jsonify({
                'success': False,
                'error': f"Batch limited to {MAX_BATCH_ITEMS} items per request, "
                         f"got {len(items)}. Split into smaller batches."
            }), 413

        analyzer_instance = get_analyzer()
        results = []

        for item in items:
            item_id = item.get('id')
            video_url = item.get('video_url')

            if not video_url or not validate_video_url(video_url):
                results.append({
                    'id': item_id,
                    'ok': False,
                    'error': f'Invalid or missing video_url for item {item_id}'
                })
                continue

            size_ok, _, size_error = check_remote_video_size(
                video_url, MAX_VIDEO_SIZE_MB)
            if not size_ok:
                results.append({
                    'id': item_id,
                    'ok': False,
                    'error': size_error
                })
                continue

            try:
                print(f"[Batch] Analyzing item {item_id}: {video_url}")
                analysis_result = analyzer_instance.analyze(
                    video_url,
                    max_size_mb=MAX_VIDEO_SIZE_MB,
                    max_duration_s=MAX_VIDEO_DURATION_SECONDS
                )
                cleanup_temp_files()

                results.append({
                    'id': item_id,
                    'ok': True,
                    'report': analysis_result
                })
            except Exception as e:
                print(f"[Batch] Error on item {item_id}: {str(e)}")
                cleanup_temp_files()
                results.append({
                    'id': item_id,
                    'ok': False,
                    'error': str(e)
                })

        return jsonify({'results': results}), 200

    except Exception as e:
        print(f"Batch error: {str(e)}")
        print(traceback.format_exc())
        cleanup_temp_files()
        return jsonify({
            'success': False,
            'error': str(e),
            'details': 'An error occurred during batch behavioral analysis'
        }), 500


@app.errorhandler(404)
def not_found(e):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(e):
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    # Create temp directory if it doesn't exist
    os.makedirs(app.config.get('TEMP_DIR', 'temp'), exist_ok=True)

    host = app.config.get('HOST', '0.0.0.0')
    port = app.config.get('PORT', 5000)

    print("=" * 60)
    print("Starting Behavioral Analysis Microservice...")
    print(f"Environment: {ENV_NAME} | limits: {MAX_VIDEO_SIZE_MB}MB / "
          f"{MAX_VIDEO_DURATION_SECONDS}s / batch {MAX_BATCH_ITEMS}")
    print("=" * 60)
    print("\nEndpoints available:")
    print("  - GET  /health          - Health check and model accuracy")
    print("  - GET  /live            - Liveness probe (always cheap)")
    print("  - GET  /ready           - Readiness probe (200 when model loaded)")
    print("  - POST /analyze-behavior - Analyze video behavior")
    print(f"\nRunning on: http://{host}:{port}")
    print("=" * 60)

    # Run without debug mode for production use
    # No virtual environment required - runs with standard python command
    app.run(debug=False, host=host, port=port)
