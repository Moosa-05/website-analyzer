# WebScope AI Architecture

## 1. Frontend
- **React + Vite**: Fast, modern frontend framework.
- **TailwindCSS**: Utility-first styling.
- **Recharts**: Data visualization.

## 2. Backend
- **FastAPI**: Async, high-performance API server.
- **Playwright (Chromium)**: Headless browser for rendering and interacting with sites. Uses persistent contexts managed by `BrowserPoolManager` to prevent zombie processes and memory leaks.
- **Alembic + SQLAlchemy**: Database schema migrations and connection pooling.
- **SlowAPI**: Rate limiting middleware to prevent abuse.

## 3. Intelligence Pipeline
1. **Scraping (`WebScraper`)**: Fetches HTML, inner text, and captures screenshots on failure. Includes stealth headers and human-like interaction patterns to bypass bot protection.
2. **Analysis (`DeterministicAnalyzer`)**: Local heuristics algorithm to compute hard scores (SEO, Performance, Security). Applies score caps if extraction fails or confidence is low.
3. **AI Generation (`GroqProvider`)**: Sends cleaned text and deterministic scores to a Llama-3 model via Groq for fast, accurate qualitative insights. Incorporates fallback mechanisms if the AI is unreachable or the scrape critically failed.

## 4. Resource Management
The `BrowserPoolManager` maintains a static pool of `BrowserContext` objects. This limits the total memory footprint. Contexts are automatically recycled if they become stale (>1hr) or have served too many pages (>50).
