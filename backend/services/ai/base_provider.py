from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseAIProvider(ABC):
    @abstractmethod
    async def analyze(self, structured_data: Dict[str, Any], scores: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyzes the structured data and scores and returns a dictionary with:
        strengths, weaknesses, drawbacks, improvements, seo_recommendations,
        ux_recommendations, content_quality_analysis, credibility_insights
        """
        pass
