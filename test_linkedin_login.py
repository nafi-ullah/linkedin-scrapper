#!/usr/bin/env python3
"""
Test script for LinkedIn login functionality
"""
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
import os
import asyncio
from linkedin_scraper import LinkedInScraper

async def test_linkedin_login():
    """Test LinkedIn login and profile scraping"""
    
    print("🚀 Initializing LinkedIn Scraper...")
    scraper = LinkedInScraper()
    
    if scraper.driver is None:
        print("❌ Chrome driver not available. Cannot test login.")
        return
    
    print("✅ Chrome driver initialized successfully")
    
    # Test login
    email = os.getenv("LOGIN_EMAIL")
    password = os.getenv("LOGIN_PASSWORD")
    
    print(f"🔐 Testing login with email: {email}")
    
    # Test login method
    login_success = scraper.login(email, password)
    
    if login_success:
        print("✅ Login successful!")
        
        # Test if we're logged in
        is_logged_in = scraper.is_logged_in()
        print(f"🔍 Login status check: {'✅ Logged in' if is_logged_in else '❌ Not logged in'}")
        
        # Test profile scraping
        print("🌐 Testing profile scraping...")
        profile_data = await scraper.scrape_profile("nafi-ullah-shafin-8b676b6d9h", email, password)
        
        if profile_data:
            print("✅ Profile scraping successful!")
            print(f"📊 Extracted data: {len(profile_data)} fields")
            for key, value in profile_data.items():
                if isinstance(value, str) and len(value) > 100:
                    print(f"  {key}: {value[:100]}...")
                elif isinstance(value, list):
                    print(f"  {key}: {len(value)} items")
                else:
                    print(f"  {key}: {value}")
        else:
            print("❌ Profile scraping failed")
    else:
        print("❌ Login failed")
    
    # Clean up
    scraper.close()
    print("🧹 Cleanup completed")

if __name__ == "__main__":
    asyncio.run(test_linkedin_login()) 