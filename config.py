"""
Configuration file for LinkedIn Profile Scraper API
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration"""
    
    # Database settings
    DATABASE_PATH = os.getenv("DATABASE_PATH", "linkedin_profiles.db")
    
    # API settings
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", 8000))
    API_DEBUG = os.getenv("API_DEBUG", "false").lower() == "true"
    
    # Scraping settings
    SCRAPING_DELAY_MIN = float(os.getenv("SCRAPING_DELAY_MIN", "2.0"))
    SCRAPING_DELAY_MAX = float(os.getenv("SCRAPING_DELAY_MAX", "4.0"))
    SCRAPING_TIMEOUT = int(os.getenv("SCRAPING_TIMEOUT", "10"))
    
    # Chrome driver settings
    CHROME_HEADLESS = os.getenv("CHROME_HEADLESS", "true").lower() == "true"
    CHROME_DISABLE_IMAGES = os.getenv("CHROME_DISABLE_IMAGES", "true").lower() == "true"
    CHROME_DISABLE_CSS = os.getenv("CHROME_DISABLE_CSS", "true").lower() == "true"
    CHROME_WINDOW_SIZE = os.getenv("CHROME_WINDOW_SIZE", "1920,1080")
    
    # User agent
    USER_AGENT = os.getenv("USER_AGENT", 
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    )
    
    # Rate limiting
    RATE_LIMIT_ENABLED = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
    RATE_LIMIT_REQUESTS_PER_MINUTE = int(os.getenv("RATE_LIMIT_REQUESTS_PER_MINUTE", "10"))
    
    @classmethod
    def get_chrome_options(cls) -> Dict[str, Any]:
        """Get Chrome driver options based on configuration"""
        options = {
            "headless": cls.CHROME_HEADLESS,
            "no_sandbox": True,
            "disable_dev_shm_usage": True,
            "disable_gpu": True,
            "window_size": cls.CHROME_WINDOW_SIZE,
            "user_agent": cls.USER_AGENT,
            "disable_images": cls.CHROME_DISABLE_IMAGES,
            "disable_css": cls.CHROME_DISABLE_CSS
        }
        return options
    
    @classmethod
    def get_scraping_config(cls) -> Dict[str, Any]:
        """Get scraping configuration"""
        return {
            "delay_min": cls.SCRAPING_DELAY_MIN,
            "delay_max": cls.SCRAPING_DELAY_MAX,
            "timeout": cls.SCRAPING_TIMEOUT,
            "rate_limit_enabled": cls.RATE_LIMIT_ENABLED,
            "requests_per_minute": cls.RATE_LIMIT_REQUESTS_PER_MINUTE
        } 