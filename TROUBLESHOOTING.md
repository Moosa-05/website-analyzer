# Troubleshooting Guide

## Playwright / Chromium Issues

**Issue:** Chromium fails to launch on Windows (`ProactorEventLoop` error).
**Solution:** The backend automatically applies `asyncio.WindowsProactorEventLoopPolicy()` on Windows. Do not run Uvicorn with `reload=True`, as it breaks the event loop policy across processes.

**Issue:** Zombies/Runaway Chromium processes taking up all RAM.
**Solution:** The app uses `BrowserPoolManager` to strictly limit the number of active browser contexts (`MAX_CONCURRENT_BROWSERS`). Contexts are forcefully recycled after an hour or 50 pages. Adjust the limit in `.env` if your system is constrained.

## AI Hallucination & Fake Data
**Issue:** The engine returns good SEO scores for a Cloudflare blocked page.
**Solution:** The system uses `DeterministicAnalyzer` combined with confidence scoring. If a page blocks the scraper, the `critical_failure` flag is set, and the AI is bypassed entirely to prevent hallucinating a fake response.

## Database
**Issue:** Alembic migration errors on startup.
**Solution:** Ensure your `DATABASE_URL` is correctly formatted. If using SQLite locally, you must provide absolute paths or correct relative paths. If using Docker, ensure the `db` container is fully healthy before the `backend` container starts.
