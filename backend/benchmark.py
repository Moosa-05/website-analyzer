import asyncio
import aiohttp
import time
import json
from pprint import pprint

DOMAINS = [
    "https://example.com",
    "https://github.com",
    "https://openai.com",
    "https://docs.python.org",
    "https://chatgpt.com",
    "https://claude.ai"
]

async def analyze_domain(session, url):
    print(f"Starting analysis for: {url}")
    start = time.time()
    try:
        async with session.post(
            "http://127.0.0.1:8000/api/analyze",
            json={"url": url},
            timeout=180
        ) as response:
            data = await response.json()
            duration = round(time.time() - start, 2)
            
            status = data.get("status", "unknown")
            overall = data.get("scores", {}).get("overall", 0)
            confidence = data.get("scrape_confidence", "unknown")
            is_critical = data.get("critical_failure", False)
            site_type = data.get("site_type", "unknown")
            
            print(f"\n[{status.upper()}] {url} - {duration}s")
            print(f"  Overall Score: {overall}")
            print(f"  Confidence: {confidence}")
            print(f"  Site Type: {site_type}")
            print(f"  Critical Failure: {is_critical}")
            
            if is_critical or confidence == 'low':
                print(f"  Screenshot: {data.get('screenshot_path')}")
                print(f"  Snapshot: {data.get('snapshot_dir')}")
                
            return data
            
    except Exception as e:
        print(f"[ERROR] {url} - {e}")
        return None

async def run_benchmark():
    async with aiohttp.ClientSession() as session:
        tasks = [analyze_domain(session, domain) for domain in DOMAINS]
        results = await asyncio.gather(*tasks)
        
        print("\n=== SYSTEM HEALTH ===")
        async with session.get("http://127.0.0.1:8000/api/system/health") as response:
            health = await response.json()
            pprint(health)

if __name__ == "__main__":
    asyncio.run(run_benchmark())
