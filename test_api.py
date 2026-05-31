"""
Unit tests for the Behavioral Analysis API
Run with: pytest test_api.py -v
"""

import pytest
import json
from app import app
from utils import (
    validate_video_url, 
    format_timestamp,
    sanitize_filename,
    get_confidence_interpretation
)


@pytest.fixture
def client():
    """Create a test client for the Flask app"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


class TestHealthEndpoint:
    """Tests for the /health endpoint"""
    
    def test_health_check(self, client):
        """Test health check returns 200"""
        response = client.get('/health')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert 'service' in data


class TestAnalyzeEndpoint:
    """Tests for the /analyze-behavior endpoint"""
    
    def test_missing_video_url(self, client):
        """Test that missing video_url returns 400"""
        response = client.post(
            '/analyze-behavior',
            json={},
            content_type='application/json'
        )
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'video_url' in data['error']
    
    def test_invalid_content_type(self, client):
        """Test that non-JSON content type returns 400"""
        response = client.post(
            '/analyze-behavior',
            data='not json',
            content_type='text/plain'
        )
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_invalid_video_url(self, client):
        """Test that invalid URL format returns 400"""
        response = client.post(
            '/analyze-behavior',
            json={'video_url': 'not-a-valid-url'},
            content_type='application/json'
        )
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'Invalid' in data['error']


class TestUtilityFunctions:
    """Tests for utility functions"""
    
    def test_validate_video_url_valid(self):
        """Test URL validation with valid URLs"""
        valid_urls = [
            'https://example.com/video.mp4',
            'http://cloudinary.com/video/sample',
            'https://s3.amazonaws.com/bucket/video.avi',
        ]
        
        for url in valid_urls:
            assert validate_video_url(url) is True
    
    def test_validate_video_url_invalid(self):
        """Test URL validation with invalid URLs"""
        invalid_urls = [
            'not-a-url',
            'ftp://example.com/video.mp4',
            'javascript:alert(1)',
            '',
        ]
        
        for url in invalid_urls:
            assert validate_video_url(url) is False
    
    def test_format_timestamp(self):
        """Test timestamp formatting"""
        assert format_timestamp(65) == "1:05"
        assert format_timestamp(125) == "2:05"
        assert format_timestamp(0) == "0:00"
        assert format_timestamp(3661) == "61:01"
    
    def test_sanitize_filename(self):
        """Test filename sanitization"""
        assert sanitize_filename("file<>name.txt") == "filename.txt"
        assert sanitize_filename("file with spaces") == "file_with_spaces"
        assert sanitize_filename("   trim   ") == "trim"
    
    def test_confidence_interpretation(self):
        """Test confidence score interpretation"""
        assert "Excellent" in get_confidence_interpretation(85)
        assert "Good" in get_confidence_interpretation(70)
        assert "Fair" in get_confidence_interpretation(55)
        assert "Low" in get_confidence_interpretation(40)
        assert "Very Low" in get_confidence_interpretation(20)


class TestErrorHandling:
    """Tests for error handling"""
    
    def test_404_handler(self, client):
        """Test 404 error handler"""
        response = client.get('/nonexistent-endpoint')
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert data['success'] is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
