import os
import json
from openai import AsyncOpenAI
from .base_provider import BaseAIProvider
from typing import Dict, Any

class OpenRouterProvider(BaseAIProvider):
    def __init__(self):
        api_key = os.getenv("OPENROUTER_API_KEY")
        if api_key:
            self.client = AsyncOpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=api_key,
            )
            # Use a free model
            self.model = "meta-llama/llama-3-8b-instruct:free"
        else:
            self.client = None

    async def analyze(self, structured_data: Dict[str, Any], scores: Dict[str, Any]) -> Dict[str, Any]:
        if not self.client:
            raise Exception("OpenRouter API key not configured")

        prompt = self._build_prompt(structured_data, scores)
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a website analysis API that outputs only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={ "type": "json_object" }
        )
        
        content = response.choices[0].message.content
        return json.loads(content)

    def _build_prompt(self, structured_data: Dict[str, Any], scores: Dict[str, Any]) -> str:
        compressed_metrics = {
            "site_type": structured_data.get("site_type", "unknown"),
            "word_count": structured_data.get("word_count", 0),
            "extraction_method": structured_data.get("extraction_method"),
            "scrape_confidence": structured_data.get("scrape_confidence", "high"),
            "is_https": structured_data.get("is_https"),
            "has_viewport": structured_data.get("has_viewport"),
            "has_schema": structured_data.get("has_schema"),
            "title_exists": bool(structured_data.get("title")),
            "meta_description_exists": bool(structured_data.get("meta_description")),
            "headings_structure": {
                "h1_count": len(structured_data.get("headings", {}).get("h1", [])),
                "h2_count": len(structured_data.get("headings", {}).get("h2", [])),
            },
            "images_metrics": {
                "total": structured_data.get("images_count", 0),
                "missing_alt": structured_data.get("images_missing_alt", 0)
            },
            "performance_metrics": {
                "scripts": structured_data.get("scripts_count", 0),
                "css": structured_data.get("css_count", 0)
            },
            "keyword_density": structured_data.get("keyword_density", [])[:5]
        }

        return f"""
You are an expert technical SEO and Web Accessibility auditor. You are reviewing a {compressed_metrics['site_type']} website.
Analyze the following strict, structured metrics and health scores to provide actionable insights. 
CRITICAL RULES:
1. NEVER hallucinate fake insights. Base all recommendations ONLY on the exact JSON metrics provided below.
2. If a metric is 0 or missing, state that it is missing. Do not guess.
3. Tailor your advice specifically to the fact that this is a {compressed_metrics['site_type']} site.
4. If scrape_confidence is 'low', explicitly mention that the analysis is based on limited data.
5. EXTREMELY IMPORTANT: If the site_type is 'protected_saas_application', your JSON response MUST be EXACTLY this, with no exceptions:
{{
  "strengths": ["Enterprise anti-bot protection active"],
  "weaknesses": ["Not applicable due to anti-bot protection"],
  "drawbacks": ["Not applicable due to anti-bot protection"],
  "improvements": ["Not applicable due to anti-bot protection"],
  "seo_recommendations": ["Not applicable due to anti-bot protection"],
  "ux_recommendations": ["Not applicable due to anti-bot protection"],
  "content_quality_analysis": "Content hidden behind anti-bot protection or authentication wall.",
  "credibility_insights": "The site is protected by an enterprise anti-bot or authentication wall."
}}

Extracted Metrics:
{json.dumps(compressed_metrics, indent=2)}

Computed Scores:
{json.dumps(scores, indent=2)}

Based on the actual provided metrics, return a JSON response matching the following schema. ONLY output valid JSON.

{{
  "strengths": ["List of REAL strengths found in the data (e.g., HTTPS present, good mobile viewport)"],
  "weaknesses": ["List of REAL weaknesses (e.g., {compressed_metrics['images_metrics']['missing_alt']} images missing alt tags)"],
  "drawbacks": ["List of consequences of these exact weaknesses"],
  "improvements": ["List of actionable steps to fix the specific issues found"],
  "seo_recommendations": ["SEO recommendations tailored to a {compressed_metrics['site_type']} site based on REAL data"],
  "ux_recommendations": ["UX/Accessibility recommendations based on REAL data"],
  "content_quality_analysis": "A strict analysis mentioning the exact word count ({compressed_metrics['word_count']}) and its adequacy",
  "credibility_insights": "A strict analysis mentioning HTTPS status"
}}
"""
