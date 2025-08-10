#!/usr/bin/env python3
"""
Interactive test script for LinkedIn login functionality
Runs in non-headless mode to handle checkpoint challenges
"""
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
import os
import asyncio
from linkedin_scraper import LinkedInScraper

async def test_linkedin_login_interactive():
    """Test LinkedIn login and profile scraping in interactive mode"""
    
    print("🚀 Initializing LinkedIn Scraper in interactive mode...")
    print("📱 Browser will open so you can complete any verification steps manually")
    
    # Initialize scraper in non-headless mode
    scraper = LinkedInScraper(headless=False)
    
    if scraper.driver is None:
        print("❌ Chrome driver not available. Cannot test login.")
        return
    
    print("✅ Chrome driver initialized successfully (non-headless mode)")
    
    # Test login
    email = os.getenv("LOGIN_EMAIL")
    password = os.getenv("LOGIN_PASSWORD")
    
    print(f"🔐 Testing login with email: {email}")
    print("💡 If LinkedIn asks for verification, please complete it in the browser window")
    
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
        print("💡 You may need to complete verification manually in the browser")
        print("   The browser will remain open for you to complete any required steps")
        
        # Keep browser open for manual verification
        input("Press Enter when you've completed verification (or to close browser)...")
        
        # Check login status again
        is_logged_in = scraper.is_logged_in()
        if is_logged_in:
            print("✅ Manual verification completed! Now logged in.")
            
            # Try profile scraping again
            print("🌐 Testing profile scraping after manual verification...")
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
                print("❌ Profile scraping failed even after verification")
        else:
            print("❌ Still not logged in after manual verification")
    
    # Clean up
    input("Press Enter to close browser and cleanup...")
    scraper.close()
    print("🧹 Cleanup completed")

if __name__ == "__main__":
    asyncio.run(test_linkedin_login_interactive()) 