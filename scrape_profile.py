#!/usr/bin/env python3
"""
Simple command-line script to scrape LinkedIn profiles with login
"""
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
import os
import asyncio
import sys
from linkedin_scraper import LinkedInScraper

async def main():
    if len(sys.argv) < 2:
        print("Usage: python scrape_profile.py <linkedin_profile_id>")
        print("Example: python scrape_profile.py nafi-ullah-shafin-8b676b6d9h")
        return
    
    profile_id = sys.argv[1]
    email = os.getenv("LOGIN_EMAIL")
    password = os.getenv("LOGIN_PASSWORD")
    
    print(f"🚀 Starting LinkedIn profile scraping for: {profile_id}")
    print(f"🔐 Using credentials: {email}")
    
    try:
        # Initialize scraper
        scraper = LinkedInScraper()
        
        if scraper.driver is None:
            print("❌ Chrome driver not available. Please install Chrome/Chromium browser.")
            return
        
        print("✅ Chrome driver initialized successfully")
        
        # Scrape profile
        print("🌐 Scraping profile...")
        profile_data = await scraper.scrape_profile(profile_id, email, password)
        
        if profile_data:
            print("✅ Profile scraping completed successfully!")
            print("\n📊 Extracted Profile Data:")
            print("=" * 50)
            
            for key, value in profile_data.items():
                if isinstance(value, str) and len(value) > 100:
                    print(f"{key}: {value[:100]}...")
                elif isinstance(value, list):
                    print(f"{key}: {len(value)} items")
                    if value and isinstance(value[0], dict):
                        for i, item in enumerate(value[:3]):  # Show first 3 items
                            print(f"  {i+1}. {item}")
                    elif value:
                        for i, item in enumerate(value[:5]):  # Show first 5 items
                            print(f"  {i+1}. {item}")
                else:
                    print(f"{key}: {value}")
            
            print("=" * 50)
        else:
            print("❌ Profile scraping failed")
        
        # Clean up
        scraper.close()
        print("🧹 Cleanup completed")
        
    except Exception as e:
        print(f"❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main()) 