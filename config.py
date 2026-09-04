"""
Configuration settings for the Behavioral Analysis Service
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Base configuration"""
    
    # Flask Configuration
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # Video Processing
    MAX_VIDEO_SIZE_MB = int(os.getenv('MAX_VIDEO_SIZE_MB', 100))
    FRAME_EXTRACTION_FPS = int(os.getenv('FRAME_EXTRACTION_FPS', 5))
    MAX_VIDEO_DURATION_SECONDS = int(os.getenv('MAX_VIDEO_DURATION_SECONDS', 120))
    MAX_BATCH_ITEMS = int(os.getenv('MAX_BATCH_ITEMS', 5))
    
    # Temporary Files
    TEMP_DIR = os.getenv('TEMP_DIR', 'temp')
    AUTO_CLEANUP = os.getenv('AUTO_CLEANUP', 'True').lower() == 'true'
    
    # Analysis Configuration
    EMOTION_CONFIDENCE_THRESHOLD = float(os.getenv('EMOTION_CONFIDENCE_THRESHOLD', 0.5))
    MIN_PAUSE_DURATION_SECONDS = float(os.getenv('MIN_PAUSE_DURATION_SECONDS', 0.3))
    JITTER_THRESHOLD = float(os.getenv('JITTER_THRESHOLD', 0.01))
    SHIMMER_THRESHOLD = float(os.getenv('SHIMMER_THRESHOLD', 0.05))
    
    # Model Configuration
    USE_DEEPFACE = os.getenv('USE_DEEPFACE', 'True').lower() == 'true'
    FER_MTCNN = os.getenv('FER_MTCNN', 'True').lower() == 'true'
    
    # API Configuration
    REQUEST_TIMEOUT_SECONDS = int(os.getenv('REQUEST_TIMEOUT_SECONDS', 300))
    MAX_CONTENT_LENGTH_MB = int(os.getenv('MAX_CONTENT_LENGTH_MB', 200))
    
    @staticmethod
    def init_app(app):
        """Initialize application with this config"""
        # Create temp directory if it doesn't exist
        os.makedirs(Config.TEMP_DIR, exist_ok=True)


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
