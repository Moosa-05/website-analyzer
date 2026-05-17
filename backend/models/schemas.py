from pydantic import BaseModel, HttpUrl
from typing import Dict, Any, List, Optional
from datetime import datetime

class AnalyzeRequest(BaseModel):
    url: HttpUrl

class HealthScores(BaseModel):
    overall: int
    seo: int
    accessibility: int
    security: int
    performance: int
    content: int
    mobile: int
    low_confidence_analysis: bool = False
    seo_confidence: int = 100
    content_confidence: int = 100
    performance_confidence: int = 100

class AIInsights(BaseModel):
    strengths: List[str]
    weaknesses: List[str]
    drawbacks: List[str]
    improvements: List[str]
    seo_recommendations: List[str]
    ux_recommendations: List[str]
    content_quality_analysis: str
    credibility_insights: str

class AnalyzeResponse(BaseModel):
    status: str
    url: str
    scrape_method: Optional[str] = None
    word_count: Optional[int] = 0
    site_type: Optional[str] = "unknown"
    scores: Optional[HealthScores] = None
    technical_stats: Optional[Dict[str, Any]] = None
    seo_findings: Optional[Dict[str, Any]] = None
    ai_insights: Optional[AIInsights] = None
    fallback_used: bool = False
    error: Optional[str] = None
    scrape_confidence: Optional[str] = "high"
    confidence_score: Optional[int] = 100
    blocked_by_site: bool = False
    partial_analysis: bool = False
    critical_failure: bool = False
    screenshot_path: Optional[str] = None
    snapshot_dir: Optional[str] = None
    retries: Optional[int] = 0
    hydration_completed: Optional[bool] = False
    dom_size: Optional[int] = 0
    rendered_content_size: Optional[int] = 0
    stealth_enabled: Optional[bool] = False
    browser_channel: Optional[str] = "unknown"
    cloudflare_detected: Optional[bool] = False
    telemetry: Optional[Dict[str, Any]] = None
