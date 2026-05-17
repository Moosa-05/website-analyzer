import logging
import os
from typing import Dict, Any, Tuple
from .groq_provider import GroqProvider
from backend.services.analyzer import DeterministicAnalyzer

logger = logging.getLogger(__name__)

class AIOrchestrator:
    def __init__(self):
        self.providers = []
        
        if os.environ.get("AI_SIMULATE_FAILURE", "").lower() == "true":
            logger.warning("AI_SIMULATE_FAILURE is active. AI providers will be skipped.")
            return
            
        try:
            self.providers.append(GroqProvider())
            logger.info("Groq provider initialized.")
        except Exception as e:
            logger.warning(f"Groq provider not initialized: {e}")

    def _validate_schema(self, insights: Any) -> Dict[str, Any]:
        """Ensures the AI output strictly matches the expected format, sanitizing if needed."""
        default_list = ["Analysis not provided"]
        
        if not isinstance(insights, dict):
            logger.warning(f"AI insights were not a dict, got {type(insights)}. Using defaults.")
            insights = {}
            
        def safe_list(val):
            if isinstance(val, list):
                # Ensure all elements are strings
                return [str(v) for v in val] if val else default_list
            elif isinstance(val, str) and val.strip():
                return [val]
            return default_list

        return {
            "strengths": safe_list(insights.get("strengths")),
            "weaknesses": safe_list(insights.get("weaknesses")),
            "drawbacks": safe_list(insights.get("drawbacks")),
            "improvements": safe_list(insights.get("improvements")),
            "seo_recommendations": safe_list(insights.get("seo_recommendations")),
            "ux_recommendations": safe_list(insights.get("ux_recommendations")),
            "content_quality_analysis": str(insights.get("content_quality_analysis", "Content analysis unavailable.")),
            "credibility_insights": str(insights.get("credibility_insights", "Credibility analysis unavailable."))
        }

    async def get_insights(self, data: Dict[str, Any], scores: Dict[str, Any]) -> tuple[Dict[str, Any], bool]:
        """
        Tries providers in order. If all fail, falls back to deterministic local analysis.
        Returns (insights_dict, fallback_used_boolean)
        """
        logger.error(f"!!! CHECKING BYPASS !!! Site Type is: '{data.get('site_type')}'")
        
        if data.get("site_type") == "protected_saas_application":
            logger.error("!!! BYPASS ACTUALLY TRIGGERED !!!")
            return {
                "strengths": ["Enterprise anti-bot protection active"],
                "weaknesses": ["Not applicable due to anti-bot protection"],
                "drawbacks": ["Not applicable due to anti-bot protection"],
                "improvements": ["Not applicable due to anti-bot protection"],
                "seo_recommendations": ["Not applicable due to anti-bot protection"],
                "ux_recommendations": ["Not applicable due to anti-bot protection"],
                "content_quality_analysis": "Content hidden behind anti-bot protection or authentication wall.",
                "credibility_insights": "The site is protected by an enterprise anti-bot or authentication wall."
            }, False

        for provider in self.providers:
            try:
                insights = await provider.analyze(data, scores)
                valid_insights = self._validate_schema(insights)
                logger.info({"message": f"Successfully retrieved insights from {provider.__class__.__name__}"})
                return valid_insights, False
            except Exception as e:
                logger.error({"message": f"Provider {provider.__class__.__name__} failed", "error": str(e)})
                continue
                
        # Fallback to local deterministic analysis
        logger.warning({"message": "All AI providers failed. Falling back to local deterministic analysis."})
        analyzer = DeterministicAnalyzer(data)
        return analyzer.get_local_recommendations(), True
