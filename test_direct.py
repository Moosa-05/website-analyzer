import asyncio
from backend.services.scraper import WebScraper

async def main():
    urls = [
        "https://nodejs.org",
        "https://github.com",
        "https://vercel.com",
        "https://chatgpt.com",
        "https://claude.ai"
    ]
    
    for url in urls:
        print(f"\n--- Testing {url} ---")
        scraper = WebScraper(url)
        data = await scraper.scrape()
        print(f"Status: {data.get('error', 'Success')}")
        print(f"Method: {data.get('extraction_method')}")
        print(f"Confidence: {data.get('scrape_confidence')} ({data.get('confidence_score')})")
        print(f"Blocked: {data.get('blocked_detected')} ({data.get('block_reason')})")
        print(f"Words: {data.get('word_count')}")
        print(f"Title: {data.get('title')}")
        print(f"Hydration: {data.get('hydration_completed')}")

if __name__ == "__main__":
    asyncio.run(main())
