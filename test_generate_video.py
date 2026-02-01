import os
import pytest
import requests

# Base URL of your running FastAPI server
BASE_URL = "http://127.0.0.1:8000"

# Output folder path
OUTPUT_FOLDER = "output"

@pytest.mark.parametrize("text_input", ["Hello world", "This is a test", "FastAPI video"])
def test_generate_video_endpoint(text_input):
    # Send POST request
    response = requests.post(f"{BASE_URL}/generate-video", json={"text": text_input})
    
    # Check HTTP status code
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    data = response.json()
    
    # Check JSON response contains video_url
    assert "video_url" in data, "Response JSON missing 'video_url'"

    video_path = os.path.join(".", data["video_url"].lstrip("/"))
    
    # Check video file exists
    assert os.path.exists(video_path), f"Video file not found: {video_path}"

    # Optional: check file size > 0
    assert os.path.getsize(video_path) > 0, f"Video file is empty: {video_path}"

    print(f"✅ Video generated and verified: {video_path}")
