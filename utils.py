"""
Utility functions for the behavioral analysis service
"""

import os
import glob
import re
from urllib.parse import urlparse
from typing import List


def validate_video_url(url: str) -> bool:
    """
    Validate if the provided URL is a valid video URL
    
    Args:
        url: URL string to validate
        
    Returns:
        True if valid, False otherwise
    """
    try:
        result = urlparse(url)
        
        # Check if URL has scheme and netloc
        if not all([result.scheme, result.netloc]):
            return False
        
        # Check if scheme is http or https
        if result.scheme not in ['http', 'https']:
            return False
        
        # Check for common video file extensions
        video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv']
        path_lower = result.path.lower()
        
        # Allow URLs without extension (e.g., Cloudinary URLs with transformations)
        # or URLs with video extensions
        if any(ext in path_lower for ext in video_extensions):
            return True
        
        # Also accept URLs from known video hosting services
        known_hosts = ['cloudinary.com', 'vimeo.com', 'youtube.com', 
                      's3.amazonaws.com', 'googleapis.com']
        if any(host in result.netloc for host in known_hosts):
            return True
        
        # If no extension but looks like a video URL, accept it
        if 'video' in url.lower() or result.path == '':
            return True
            
        return False
        
    except Exception:
        return False


def cleanup_temp_files(directory: str = 'temp', pattern: str = '*'):
    """
    Clean up temporary files in the specified directory
    
    Args:
        directory: Directory to clean up (default: 'temp')
        pattern: File pattern to match (default: '*' for all files)
    """
    try:
        if not os.path.exists(directory):
            return
        
        files = glob.glob(os.path.join(directory, pattern))
        
        for file_path in files:
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
                    print(f"Cleaned up: {file_path}")
            except Exception as e:
                print(f"Could not delete {file_path}: {e}")
                
    except Exception as e:
        print(f"Error during cleanup: {e}")


def format_timestamp(seconds: float) -> str:
    """
    Format seconds to MM:SS format
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted string in MM:SS format
    """
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes}:{secs:02d}"


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing invalid characters
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip('. ')
    # Replace spaces with underscores
    sanitized = sanitized.replace(' ', '_')
    
    return sanitized if sanitized else 'untitled'


def calculate_video_metrics(duration: float, frames_analyzed: int) -> dict:
    """
    Calculate additional video metrics
    
    Args:
        duration: Video duration in seconds
        frames_analyzed: Number of frames analyzed
        
    Returns:
        Dictionary with calculated metrics
    """
    fps_effective = frames_analyzed / duration if duration > 0 else 0
    
    return {
        'duration_minutes': round(duration / 60, 2),
        'duration_seconds': round(duration, 2),
        'frames_analyzed': frames_analyzed,
        'effective_fps': round(fps_effective, 2)
    }


def get_confidence_interpretation(score: float) -> str:
    """
    Get human-readable interpretation of confidence score
    
    Args:
        score: Confidence score (0-100)
        
    Returns:
        Interpretation string
    """
    if score >= 80:
        return "Excellent - Candidate displays strong confidence and composure"
    elif score >= 65:
        return "Good - Candidate shows adequate confidence with minor nervousness"
    elif score >= 50:
        return "Fair - Moderate confidence with noticeable signs of nervousness"
    elif score >= 35:
        return "Low - Significant nervousness detected, confidence is lacking"
    else:
        return "Very Low - Candidate appears highly nervous and uncertain"


def get_nervousness_interpretation(level: str) -> str:
    """
    Get human-readable interpretation of nervousness level
    
    Args:
        level: Nervousness level (Low/Medium/High)
        
    Returns:
        Interpretation string
    """
    interpretations = {
        "Low": "Candidate appears calm and composed throughout the interview",
        "Medium": "Some signs of nervousness detected, but generally manageable",
        "High": "Significant nervousness indicators present, may impact performance"
    }
    
    return interpretations.get(level, "Unknown nervousness level")


def validate_audio_quality(audio_path: str) -> dict:
    """
    Validate audio quality before processing
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        Dictionary with validation results
    """
    import librosa
    import numpy as np
    
    try:
        y, sr = librosa.load(audio_path, sr=None, duration=5)  # Load first 5 seconds
        
        if len(y) == 0:
            return {'valid': False, 'reason': 'Audio file is empty'}
        
        # Check if audio is too quiet
        rms = librosa.feature.rms(y=y)[0]
        max_rms = np.max(rms)
        
        if max_rms < 0.01:
            return {'valid': False, 'reason': 'Audio level too low'}
        
        return {'valid': True, 'sample_rate': sr, 'duration': len(y) / sr}
        
    except Exception as e:
        return {'valid': False, 'reason': f'Error loading audio: {str(e)}'}


def generate_analysis_summary(analysis_result: dict) -> str:
    """
    Generate a human-readable summary of the analysis
    
    Args:
        analysis_result: The complete analysis result dictionary
        
    Returns:
        Summary string
    """
    confidence = analysis_result['confidence_score']
    nervousness = analysis_result['nervousness_level']
    stress_events = len(analysis_result['stress_events'])
    
    summary = f"""
    Behavioral Analysis Summary:
    - Overall Confidence Score: {confidence}/100
    - Nervousness Level: {nervousness}
    - Stress Events Detected: {stress_events}
    
    Interpretation:
    {get_confidence_interpretation(confidence)}
    {get_nervousness_interpretation(nervousness)}
    """
    
    return summary.strip()
