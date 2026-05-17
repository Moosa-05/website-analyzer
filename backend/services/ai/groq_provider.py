import os
import json
import logging
from typing import Dict, Any, Tuple
from groq import AsyncGroq
from backend.services.ai.base_provider import BaseAIProvider

logger = logging.getLogger(__name__)

class GroqProvider(BaseAIProvider):
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY environment variable is not set")
        self.client = AsyncGroq(api_key=self.api_key)
        self.model = "llama-3.1-8b-instant"

    async def analyze(self, scraped_data: Dict[str, Any], health_scores: Dict[str, Any]) -> Dict[str, Any]:
        prompt = self._build_prompt(scraped_data, health_scores)
        
        try:
            response = await self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert website auditor. Output your response ONLY as a raw JSON object matching the requested schema. Do not include markdown code blocks or explanations."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=0.2,
                max_tokens=1024,
                response_format={"type": "json_object"}
            )
            
            raw_content = response.choices[0].message.content
            return self._parse_response(raw_content)
            
        except Exception as e:
            logger.error({"message": "Groq API error", "error": str(e)}, exc_info=True)
            raise e

    def _build_prompt(self, scraped_data: Dict[str, Any], health_scores: Dict[str, Any]) -> str:
        # Construct a safe JSON string of extracted data, excluding huge raw text
        safe_data = {
            "title": scraped_data.get("title"),
            "meta_description": scraped_data.get("meta_description"),
            "headings": scraped_data.get("headings", {}),
            "word_count": scraped_data.get("word_count", 0),
            "site_type": scraped_data.get("site_type", "unknown"),
            "has_schema": scraped_data.get("has_schema", False)
        }
        
        return f"""
Analyze the following extracted website metrics and provide actionable recommendations.

Extracted Data:
{json.dumps(safe_data, indent=2)}

Health Scores:
{json.dumps(health_scores, indent=2)}

Produce a JSON response strictly matching this structure:
{{
    "strengths": ["string", "string"],
    "weaknesses": ["string", "string"],
    "drawbacks": ["string"],
    "improvements": ["string", "string"],
    "seo_recommendations": ["string", "string"],
    "ux_recommendations": ["string", "string"],
    "content_quality_analysis": "string",
    "credibility_insights": "string"
}}
        """

    def _parse_response(self, content: str) -> Dict[str, Any]:
        try:
            parsed = json.loads(content)
            # Ensure all required keys exist
            required_keys = ["strengths", "weaknesses", "drawbacks", "improvements", "seo_recommendations", "ux_recommendations", "content_quality_analysis", "credibility_insights"]
            for key in required_keys:
                if key not in parsed:
                    parsed[key] = [] if "recommendation" in key or key in ["strengths", "weaknesses", "drawbacks", "improvements"] else "Data unavailable"
            return parsed
        except json.JSONDecodeError as e:
            logger.error({"message": "Failed to parse Groq response as JSON", "content": content, "error": str(e)})
            return self.get_fallback_insights()
