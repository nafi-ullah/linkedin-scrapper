#!/usr/bin/env python3
"""
Test script for LinkedIn scraper functionality
"""

import asyncio
import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from linkedin_scraper import LinkedInScraper

async def test_linkedin_scraper():
    """Test LinkedIn scraper functionality"""
    print("🚀 LinkedIn Scraper Test")
    print("========================")
    print()
    
    try:
        # Initialize scraper
        print("Initializing LinkedIn scraper...")
        scraper = LinkedInScraper()
        
        if scraper.driver is None:
            print("❌ Chrome driver not available")
            print("   The scraper will use mock data for testing")
            print()
            
            # Test with mock data
            test_user_id = "test-user-123"
            print(f"Testing with mock data for user: {test_user_id}")
            
            profile_data = await scraper.scrape_profile(test_user_id)
            
            print("\n📊 Mock Profile Data:")
            print("=====================")
            for key, value in profile_data.items():
                if isinstance(value, list):
                    print(f"{key}: {len(value)} items")
                    for i, item in enumerate(value[:2]):  # Show first 2 items
                        if isinstance(item, dict):
                            print(f"  {i+1}. {list(item.items())[:2]}...")
                        else:
                            print(f"  {i+1}. {item}")
                else:
                    print(f"{key}: {value}")
            
            print("\n✅ Mock data test completed successfully!")
            
        else:
            print("✅ Chrome driver available")
            print("   Testing with real LinkedIn scraping")
            print()
            
            # Test with a real LinkedIn profile (you can change this)
            test_user_id = "nafi-ullah-shafin-8b676b6d9h"  # From your error message
            print(f"Testing with real LinkedIn profile: {test_user_id}")
            
            profile_data = await scraper.scrape_profile(test_user_id)
            
            print("\n📊 Real Profile Data:")
            print("=====================")
            for key, value in profile_data.items():
                if isinstance(value, list):
                    print(f"{key}: {len(value)} items")
                    for i, item in enumerate(value[:2]):  # Show first 2 items
                        if isinstance(item, dict):
                            print(f"  {i+1}. {list(item.items())[:2]}...")
                        else:
                            print(f"  {i+1}. {item}")
                else:
                    print(f"{key}: {value}")
            
            print("\n✅ Real scraping test completed successfully!")
        
        # Clean up
        scraper.close()
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

def main():
    """Main function"""
    try:
        success = asyncio.run(test_linkedin_scraper())
        
        if success:
            print("\n🎉 All tests completed successfully!")
            return 0
        else:
            print("\n💥 Some tests failed!")
            return 1
            
    except KeyboardInterrupt:
        print("\n⚠️  Test interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main()) 