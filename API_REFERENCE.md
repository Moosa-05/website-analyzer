# WebScope API Reference

## Base URL
`http://<domain>/api`

## Endpoints

### `POST /analyze`
Initiates a deep analysis of a target URL.

**Request Body:**
```json
{
  "url": "https://example.com"
}
```

**Response (200 OK):**
```json
{
  "status": "success",
  "url": "https://example.com",
  "word_count": 1500,
  "site_type": "landing_page",
  "scores": {
    "seo": 85,
    "performance": 90,
    "security": 100,
    "accessibility": 80,
    "content": 90,
    "overall": 89
  },
  "ai_insights": {
    "strengths": ["..."],
    "weaknesses": ["..."],
    "seo_recommendations": ["..."]
  },
  "scrape_confidence": "high",
  "critical_failure": false
}
```

### `GET /system/health`
Returns system diagnostics, useful for monitoring and Prometheus integration.

**Response (200 OK):**
```json
{
  "playwright_ok": true,
  "db_ok": true,
  "active_sessions": 1,
  "queue_depth": 0,
  "memory_usage_mb": 150.5
}
```
