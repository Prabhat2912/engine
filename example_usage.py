"""
Example usage script for the Behavioral Analysis API
"""

import requests
import json
import time


def analyze_interview_video(video_url: str, api_url: str = "http://localhost:5000"):
    """
    Analyze a video using the Behavioral Analysis API
    
    Args:
        video_url: URL to the video file
        api_url: Base URL of the API
    """
    
    print("=" * 70)
    print("Behavioral Analysis API - Example Usage")
    print("=" * 70)
    
    # Step 1: Health Check
    print("\n1. Checking API health...")
    try:
        health_response = requests.get(f"{api_url}/health", timeout=5)
        health_data = health_response.json()
        
        if health_data.get('status') == 'healthy':
            print(f"✓ API is healthy - {health_data.get('service')}")
        else:
            print("✗ API health check failed")
            return
            
    except requests.exceptions.RequestException as e:
        print(f"✗ Cannot connect to API: {e}")
        return
    
    # Step 2: Submit video for analysis
    print(f"\n2. Submitting video for analysis...")
    print(f"   Video URL: {video_url}")
    
    try:
        start_time = time.time()
        
        response = requests.post(
            f"{api_url}/analyze-behavior",
            json={"video_url": video_url},
            timeout=300  # 5 minutes timeout
        )
        
        elapsed_time = time.time() - start_time
        
        if response.status_code == 200:
            print(f"✓ Analysis completed in {elapsed_time:.1f} seconds")
        else:
            print(f"✗ Analysis failed with status code: {response.status_code}")
            print(f"   Error: {response.json()}")
            return
            
    except requests.exceptions.Timeout:
        print("✗ Request timed out. Video may be too long or server is busy.")
        return
    except requests.exceptions.RequestException as e:
        print(f"✗ Request failed: {e}")
        return
    
    # Step 3: Display results
    print("\n" + "=" * 70)
    print("ANALYSIS RESULTS")
    print("=" * 70)
    
    result = response.json()
    
    if not result.get('success'):
        print(f"✗ Analysis failed: {result.get('error')}")
        return
    
    analysis = result.get('analysis', {})
    
    # Overall Scores
    print(f"\n📊 OVERALL ASSESSMENT")
    print(f"   Confidence Score: {analysis.get('confidence_score')}/100")
    print(f"   Nervousness Level: {analysis.get('nervousness_level')}")
    
    # Detailed Metrics
    detailed = analysis.get('detailed_metrics', {})
    
    # Visual Analysis
    print(f"\n👁️  VISUAL ANALYSIS (Facial Expressions)")
    visual = detailed.get('visual_analysis', {})
    print(f"   Confidence: {visual.get('confidence_percentage')}%")
    print(f"   Nervousness: {visual.get('nervousness_percentage')}%")
    print(f"   Frames Analyzed: {visual.get('frames_analyzed')}")
    
    print(f"\n   Emotion Distribution:")
    emotions = visual.get('emotion_distribution', {})
    for emotion, percentage in sorted(emotions.items(), key=lambda x: x[1], reverse=True):
        bar = "█" * int(percentage / 5)
        print(f"      {emotion.capitalize():12} {percentage:5.1f}% {bar}")
    
    # Audio Analysis
    print(f"\n🎤 AUDIO ANALYSIS (Voice Tone)")
    audio = detailed.get('audio_analysis', {})
    print(f"   Confidence Score: {audio.get('confidence_score')}/100")
    print(f"   Jitter (frequency variation): {audio.get('jitter')}")
    print(f"   Shimmer (amplitude variation): {audio.get('shimmer')}")
    print(f"   Speech Rate: {audio.get('speech_rate_spm')} syllables/min")
    print(f"   Pitch Variation: {audio.get('pitch_variation_cv')}%")
    print(f"   Pause Count: {audio.get('pause_count')}")
    print(f"   Avg Pause Duration: {audio.get('average_pause_duration')}s")
    
    # Stress Events
    print(f"\n⚠️  STRESS EVENTS DETECTED")
    stress_events = analysis.get('stress_events', [])
    
    if stress_events:
        print(f"   Total Events: {len(stress_events)}")
        print(f"\n   Top 5 Stress Indicators:")
        for i, event in enumerate(stress_events[:5], 1):
            timestamp = event.get('timestamp', 'N/A')
            description = event.get('description', 'Unknown')
            print(f"      {i}. [{timestamp}] {description}")
    else:
        print("   No significant stress events detected ✓")
    
    # Recommendations
    print(f"\n💡 RECOMMENDATIONS")
    confidence_score = analysis.get('confidence_score', 0)
    nervousness_level = analysis.get('nervousness_level', 'Unknown')
    
    if confidence_score >= 80:
        print("   ✓ Excellent performance! Candidate shows strong confidence.")
    elif confidence_score >= 65:
        print("   ✓ Good performance with adequate confidence.")
        print("   • Consider working on maintaining eye contact")
    elif confidence_score >= 50:
        print("   ⚠ Moderate confidence detected.")
        print("   • Practice answering common questions")
        print("   • Work on vocal steadiness")
    else:
        print("   ⚠ Significant nervousness detected.")
        print("   • Recommend interview preparation training")
        print("   • Practice breathing and relaxation techniques")
        print("   • Consider mock interview sessions")
    
    if nervousness_level == "High":
        print("   • High nervousness - additional preparation recommended")
    
    print("\n" + "=" * 70)
    
    # Save full results to file
    output_file = "analysis_results.json"
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"\n📁 Full results saved to: {output_file}")
    print("=" * 70)


if __name__ == "__main__":
    # Example video URL - Replace with your actual video URL
    VIDEO_URL = "https://example.com/interview-video.mp4"
    
    # For testing with a real video, use a URL like:
    # VIDEO_URL = "https://res.cloudinary.com/demo/video/upload/sample.mp4"
    
    print("\n⚡ Behavioral Analysis API - Test Script")
    print("\nNote: Replace VIDEO_URL with your actual video URL")
    print(f"Current URL: {VIDEO_URL}\n")
    
    # Uncomment the line below to run the analysis
    # analyze_interview_video(VIDEO_URL)
    
    print("To use this script:")
    print("1. Ensure the API server is running: python app.py")
    print("2. Set VIDEO_URL to your video URL")
    print("3. Uncomment the analyze_interview_video() call")
    print("4. Run: python example_usage.py")
