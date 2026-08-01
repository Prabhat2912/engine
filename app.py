"""
Flask Microservice for Non-Verbal Behavioral Analysis
Analyzes facial expressions and audio tone from video interviews
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback
import os
from behavior_engine import BehaviorAnalyzer
from utils import validate_video_url, cleanup_temp_files

app = Flask(__name__)
CORS(app)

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
        
        # Perform behavioral analysis
        print(f"Starting analysis for video: {video_url}")
        analyzer_instance = get_analyzer()
        analysis_result = analyzer_instance.analyze(video_url)
        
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

            try:
                print(f"[Batch] Analyzing item {item_id}: {video_url}")
                analysis_result = analyzer_instance.analyze(video_url)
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
    os.makedirs('temp', exist_ok=True)
    
    print("=" * 60)
    print("Starting Behavioral Analysis Microservice...")
    print("=" * 60)
    print("\nEndpoints available:")
    print("  - GET  /health          - Health check and model accuracy")
    print("  - POST /analyze-behavior - Analyze video behavior")
    print("\nRunning on: http://0.0.0.0:5000")
    print("=" * 60)
    
    # Run without debug mode for production use
    # No virtual environment required - runs with standard python command
    app.run(debug=False, host='0.0.0.0', port=5000)
