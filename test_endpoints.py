import requests
import time
import json
import os

BASE_URL = "http://127.0.0.1:8000"

def test_analyze(url, simulate_failure=False):
    print(f"\n--- Testing URL: {url} | AI Failure Simulation: {simulate_failure} ---")
    
    # We can't directly inject env var to the running uvicorn easily via request, 
    # but since uvicorn is running in the same terminal, wait, no. 
    # I will restart uvicorn with AI_SIMULATE_FAILURE inside powershell. 
    
    start_time = time.time()
    try:
        response = requests.post(f"{BASE_URL}/api/analyze", json={"url": url}, timeout=45)
        elapsed = time.time() - start_time
        print(f"Status Code: {response.status_code}")
        print(f"Elapsed Time: {elapsed:.2f}s")
        
        try:
            data = response.json()
            print(f"Response Status Field: {data.get('status')}")
            print(f"Fallback Used: {data.get('fallback_used')}")
            if data.get("error"):
                print(f"Error Field: {data.get('error')}")
            
            # Check for strict contract fields
            contract_fields = ["status", "url", "scores", "extracted_data", "ai_insights", "fallback_used", "error"]
            missing = [f for f in contract_fields if f not in data]
            if missing:
                print(f"WARNING: Missing contract fields: {missing}")
            else:
                print("SUCCESS: All contract fields present.")
                
            if data.get("scores"):
                print(f"Overall Score: {data['scores'].get('overall')}")
            
            if data.get("ai_insights"):
                print("AI Insights strengths: ", data["ai_insights"].get("strengths", [])[:2])
                
        except json.JSONDecodeError:
            print(f"Failed to decode JSON. Raw response: {response.text[:200]}")
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    urls_to_test = [
        "https://example.com",
        "https://python.org",
        "https://react.dev"
    ]
    for url in urls_to_test:
        test_analyze(url)
