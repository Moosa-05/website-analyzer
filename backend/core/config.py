import os
import sys
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, validator, SecretStr
from typing import List, Union

class Settings(BaseSettings):
    # Server
    ENVIRONMENT: str = Field("development", env="ENVIRONMENT")
    LOG_LEVEL: str = Field("INFO", env="LOG_LEVEL")
    
    # Security
    GROQ_API_KEY: str = Field(..., env="GROQ_API_KEY")
    CORS_ORIGINS: Union[str, List[str]] = Field(["*"], env="CORS_ORIGINS")
    RATE_LIMIT_PER_MINUTE: int = Field(60, env="RATE_LIMIT_PER_MINUTE")
    MAX_PAYLOAD_SIZE_MB: int = Field(10, env="MAX_PAYLOAD_SIZE_MB")

    # Database
    DATABASE_URL: str = Field(..., env="DATABASE_URL")
    DB_POOL_SIZE: int = Field(5, env="DB_POOL_SIZE")
    DB_MAX_OVERFLOW: int = Field(10, env="DB_MAX_OVERFLOW")
    
    # Scraper
    PLAYWRIGHT_HEADLESS: bool = Field(True, env="PLAYWRIGHT_HEADLESS")
    MAX_CONCURRENT_BROWSERS: int = Field(3, env="MAX_CONCURRENT_BROWSERS")
    SCRAPER_TIMEOUT_SECONDS: int = Field(120, env="SCRAPER_TIMEOUT_SECONDS")
    PAGE_POOL_SIZE: int = Field(5, env="PAGE_POOL_SIZE")
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @validator('CORS_ORIGINS', pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

def get_settings() -> Settings:
    try:
        return Settings()
    except Exception as e:
        import logging
        logging.basicConfig(level=logging.ERROR)
        logger = logging.getLogger(__name__)
        logger.error(f"Configuration Error: Missing or invalid environment variables.")
        logger.error(str(e))
        logger.error("System requires GROQ_API_KEY and DATABASE_URL. Exiting immediately.")
        sys.exit(1)

settings = get_settings()
