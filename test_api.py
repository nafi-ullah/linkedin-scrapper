#!/usr/bin/env python3
"""
Test script for LinkedIn Profile Scraper API
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"

def test_api_health():
    """Test if the API is running"""
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ API Health Check: {response.status_code}")
        print(f"Response: {response.json()}")
        return True
    except requests.exceptions.ConnectionError:
        print("❌ API is not running. Please start the server with: python main.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_scrape_profile(linkedin_id):
    """Test scraping a LinkedIn profile"""
    try:
        payload = {"user_id": linkedin_id}
        print(f"\n🔄 Scraping LinkedIn profile: {linkedin_id}")
        
        response = requests.post(f"{BASE_URL}/scrape-linkedin", json=payload)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Profile scraped successfully!")
            print(f"User ID: {data.get('user_id')}")
            print(f"Message: {data.get('message')}")
            
            # Print some extracted data
            profile_data = data.get('data', {})
            if profile_data:
                print(f"Full Name: {profile_data.get('full_name', 'Not found')}")
                print(f"Headline: {profile_data.get('headline', 'Not found')}")
                print(f"Location: {profile_data.get('location', 'Not found')}")
                print(f"Experience Count: {len(profile_data.get('experience', []))}")
                print(f"Education Count: {len(profile_data.get('education', []))}")
                print(f"Skills Count: {len(profile_data.get('skills', []))}")
            
            return True
        else:
            print(f"❌ Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_profile(linkedin_id):
    """Test retrieving a stored profile"""
    try:
        print(f"\n📥 Retrieving stored profile: {linkedin_id}")
        
        response = requests.get(f"{BASE_URL}/profile/{linkedin_id}")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Profile retrieved successfully!")
            print(f"Full Name: {data.get('full_name', 'Not found')}")
            print(f"Headline: {data.get('headline', 'Not found')}")
            print(f"Location: {data.get('location', 'Not found')}")
            return True
        elif response.status_code == 404:
            print("❌ Profile not found in database")
            return False
        else:
            print(f"❌ Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 LinkedIn Profile Scraper API Test")
    print("=" * 50)
    
    # Test 1: API Health Check
    if not test_api_health():
        return
    
    # Test 2: Scrape a LinkedIn profile
    # Note: Replace with a real LinkedIn profile ID for testing
    test_linkedin_id = "john-doe-123"  # Example ID
    
    print(f"\n⚠️  Note: Using example LinkedIn ID: {test_linkedin_id}")
    print("   Replace with a real LinkedIn profile ID for actual testing")
    
    # Test scraping
    if test_scrape_profile(test_linkedin_id):
        # Wait a bit for processing
        time.sleep(2)
        
        # Test retrieving the profile
        test_get_profile(test_linkedin_id)
    
    print("\n" + "=" * 50)
    print("🏁 Test completed!")
    print("\nTo test with a real LinkedIn profile:")
    print("1. Find a LinkedIn profile URL (e.g., https://www.linkedin.com/in/username/)")
    print("2. Extract the username part (e.g., 'username')")
    print("3. Update the test_linkedin_id variable in this script")
    print("4. Run the test again")

if __name__ == "__main__":
    main() 