import pytest
from backend.services.scraper import WebScraper, ContentCleaner
from backend.services.analyzer import DeterministicAnalyzer

def test_content_cleaner_is_noise():
    assert ContentCleaner.is_noise("Subscribe") == True
    assert ContentCleaner.is_noise("Log in") == True
    assert ContentCleaner.is_noise("This is a legitimate paragraph of text with more than a few words.") == False

def test_content_cleaner_clean_text():
    assert ContentCleaner.clean_text("  hello   world  \n") == "hello world"

def test_analyzer_scoring():
    mock_data = {
        "title": "Test Title",
        "word_count": 1000,
        "is_https": True,
        "has_viewport": True,
        "headings": {"h1": ["Title"], "h2": []},
        "scrape_confidence": "high",
        "blocked_detected": False
    }
    
    analyzer = DeterministicAnalyzer(mock_data)
    scores = analyzer.analyze()
    
    assert "seo" in scores
    assert "performance" in scores
    assert "overall" in scores
    assert scores["critical_failure"] == False

def test_analyzer_critical_failure():
    mock_data = {
        "word_count": 0,
        "blocked_detected": True,
        "scrape_confidence": "low",
        "confidence_score": 10
    }
    
    analyzer = DeterministicAnalyzer(mock_data)
    scores = analyzer.analyze()
    
    assert scores["critical_failure"] == True
    assert scores["overall"] <= 20
