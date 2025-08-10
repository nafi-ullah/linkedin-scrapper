import time
import re
import os
import platform
from typing import Dict, Any, List
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import requests
import random
from config import Config

class LinkedInScraper:
    def __init__(self, headless: bool = None):
        self.check_chrome_availability()
        self.setup_driver(headless)
    
    def check_chrome_availability(self):
        """Check if Chrome/Chromium is available on the system"""
        import subprocess
        import shutil
        
        chrome_paths = [
            "google-chrome",
            "chromium-browser", 
            "chromium",
            "chrome"
        ]
        
        available_browsers = []
        for browser in chrome_paths:
            if shutil.which(browser):
                available_browsers.append(browser)
                print(f"✅ Found {browser}: {shutil.which(browser)}")
        
        if not available_browsers:
            print("⚠️  No Chrome/Chromium browsers found on the system")
            print("   Please install one of the following:")
            print("   - Ubuntu/Debian: sudo apt install chromium-browser")
            print("   - CentOS/RHEL: sudo yum install chromium")
            print("   - macOS: brew install --cask google-chrome")
            print("")
            print("   For now, the scraper will use mock data for testing.")
        else:
            print(f"✅ Available browsers: {', '.join(available_browsers)}")
        
        return available_browsers
        
    def setup_driver(self, headless: bool = None):
        """Setup Chrome driver with appropriate options"""
        chrome_options = Options()
        
        # Get configuration
        config = Config.get_chrome_options()
        
        # Override headless setting if specified
        if headless is not None:
            should_be_headless = headless
        else:
            should_be_headless = config["headless"]
        
        if should_be_headless:
            chrome_options.add_argument("--headless")  # Run in headless mode
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument(f"--window-size={config['window_size']}")
        chrome_options.add_argument(f"--user-agent={config['user_agent']}")
        
        # Additional options to fix common issues
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-plugins")
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--allow-running-insecure-content")
        
        # Disable images and CSS for faster loading
        if config["disable_images"]:
            chrome_options.add_argument("--disable-images")
        if config["disable_css"]:
            chrome_options.add_argument("--disable-css")
        
        # Try multiple approaches to setup Chrome driver
        self.driver = None
        
        # Method 1: Try using webdriver-manager with architecture detection
        try:
            print("Attempting to setup Chrome driver with webdriver-manager...")
            # Detect system architecture
            system_arch = platform.machine()
            print(f"System architecture: {system_arch}")
            
            # Set environment variable to force correct architecture
            if system_arch == "x86_64":
                os.environ["WDM_ARCHITECTURE"] = "64"
            elif system_arch == "aarch64":
                os.environ["WDM_ARCHITECTURE"] = "arm64"
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            print("✅ Chrome driver setup successful with webdriver-manager")
            return
        except Exception as e:
            print(f"❌ webdriver-manager failed: {e}")
        
        # Method 2: Try using system chromedriver
        try:
            print("Attempting to use system chromedriver...")
            self.driver = webdriver.Chrome(options=chrome_options)
            print("✅ Chrome driver setup successful with system chromedriver")
            return
        except Exception as e:
            print(f"❌ System chromedriver failed: {e}")
        
        # Method 3: Try using chromium-browser
        try:
            print("Attempting to use chromium-browser...")
            chrome_options.binary_location = "/usr/bin/chromium-browser"
            self.driver = webdriver.Chrome(options=chrome_options)
            print("✅ Chrome driver setup successful with chromium-browser")
            return
        except Exception as e:
            print(f"❌ chromium-browser failed: {e}")
        
        # Method 4: Try using google-chrome
        try:
            print("Attempting to use google-chrome...")
            chrome_options.binary_location = "/usr/bin/google-chrome"
            self.driver = webdriver.Chrome(options=chrome_options)
            print("✅ Chrome driver setup successful with google-chrome")
            return
        except Exception as e:
            print(f"❌ google-chrome failed: {e}")
        
        # If all methods fail, create a mock driver for testing
        print("⚠️  All Chrome driver methods failed. Creating mock driver for testing...")
        print("   Note: Scraping will not work without a proper Chrome driver")
        self.driver = None
    
    def login(self, email: str, password: str) -> bool:
        """Login to LinkedIn with provided credentials"""
        try:
            if self.driver is None:
                print("❌ Chrome driver not available. Cannot perform login.")
                return False
            
            print("🔐 Attempting to login to LinkedIn...")
            
            # Navigate to LinkedIn login page
            login_url = "https://www.linkedin.com/login"
            self.driver.get(login_url)
            
            # Wait for page to load
            time.sleep(3)
            
            # Find and fill email field
            try:
                email_field = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.ID, "username"))
                )
                email_field.clear()
                email_field.send_keys(email)
                print("✅ Email field filled")
            except Exception as e:
                print(f"❌ Could not find email field: {e}")
                return False
            
            # Find and fill password field
            try:
                password_field = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.ID, "password"))
                )
                password_field.clear()
                password_field.send_keys(password)
                print("✅ Password field filled")
            except Exception as e:
                print(f"❌ Could not find password field: {e}")
                return False
            
            # Find and click sign in button
            try:
                sign_in_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))
                )
                sign_in_button.click()
                print("✅ Sign in button clicked")
            except Exception as e:
                print(f"❌ Could not find sign in button: {e}")
                return False
            
            # Wait for login to complete and check if successful
            print("⏳ Waiting for login to complete...")
            time.sleep(8)
            
            # Check if we're redirected to LinkedIn home page or if there are any error messages
            current_url = self.driver.current_url
            print(f"📍 Current URL: {current_url}")
            
            # Check for various success scenarios
            if "feed" in current_url or "mynetwork" in current_url or "messaging" in current_url:
                print("✅ Login successful! Redirected to LinkedIn home.")
                return True
            elif "checkpoint" in current_url:
                print("⚠️  LinkedIn requires additional verification (checkpoint challenge)")
                print("   This might be due to:")
                print("   - New login location")
                print("   - New browser/device")
                print("   - Security verification required")
                print("   Please complete the verification manually in the browser")
                
                # Wait a bit more to see if user completes verification
                print("⏳ Waiting for manual verification completion...")
                time.sleep(15)
                
                # Check again after waiting
                current_url = self.driver.current_url
                if "feed" in current_url or "mynetwork" in current_url or "messaging" in current_url:
                    print("✅ Verification completed! Login successful.")
                    return True
                else:
                    print("⚠️  Still on verification page. Manual intervention may be required.")
                    return False
                    
            elif "login" in current_url:
                # Check for error messages
                try:
                    error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-error, .error, [data-test-id='login-error']")
                    if error_elements:
                        error_text = error_elements[0].text
                        print(f"❌ Login failed: {error_text}")
                    else:
                        print("❌ Login failed: Still on login page")
                    return False
                except:
                    print("❌ Login failed: Still on login page")
                    return False
            else:
                print(f"⚠️  Login status unclear. Current URL: {current_url}")
                # Check if we can find profile elements to confirm we're logged in
                try:
                    profile_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-test-id='global-nav__me'], .global-nav__me, .global-nav__profile")
                    if profile_elements:
                        print("✅ Login successful! Profile elements found.")
                        return True
                    else:
                        print("⚠️  Login status unclear. No profile elements found.")
                        return False
                except:
                    print("⚠️  Login status unclear. Could not verify profile elements.")
                    return False
                    
        except Exception as e:
            print(f"❌ Login failed with error: {e}")
            return False
    
    def is_logged_in(self) -> bool:
        """Check if currently logged into LinkedIn"""
        try:
            if self.driver is None:
                return False
            
            # Check if we can find profile elements that indicate we're logged in
            try:
                profile_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-test-id='global-nav__me'], .global-nav__me, .global-nav__profile")
                if profile_elements:
                    return True
                
                # Also check if we're on a logged-in page
                current_url = self.driver.current_url
                if "feed" in current_url or "mynetwork" in current_url or "messaging" in current_url:
                    return True
                    
                return False
            except:
                return False
        except:
            return False
    
    async def scrape_profile(self, user_id: str, email: str = None, password: str = None) -> Dict[str, Any]:
        """Scrape LinkedIn profile data"""
        try:
            # Check if driver is available
            if self.driver is None:
                print("⚠️  Chrome driver not available. Returning mock data for testing.")
                return self._get_mock_profile_data(user_id)
            
            # Check if we need to login
            if not self.is_logged_in():
                if email and password:
                    print("🔐 Not logged in. Attempting to login...")
                    if not self.login(email, password):
                        print("❌ Login failed. Cannot scrape profile without authentication.")
                        return self._get_mock_profile_data(user_id)
                else:
                    print("⚠️  Not logged in and no credentials provided. Cannot scrape profile.")
                    return self._get_mock_profile_data(user_id)
            else:
                print("✅ Already logged in to LinkedIn")
            
            # Construct LinkedIn profile URL
            profile_url = f"https://www.linkedin.com/in/{user_id}/"
            
            # Navigate to profile
            print(f"🌐 Navigating to: {profile_url}")
            self.driver.get(profile_url)
            
            # Get scraping configuration
            scraping_config = Config.get_scraping_config()
            delay = random.uniform(scraping_config["delay_min"], scraping_config["delay_max"])
            print(f"⏳ Waiting {delay:.2f} seconds for page to load...")
            time.sleep(delay)
            
            # Wait for page to load and check for common elements
            try:
                WebDriverWait(self.driver, scraping_config["timeout"]).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
                print("✅ Page body loaded")
                
                # Wait for LinkedIn-specific content
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[class*='pv-'], [class*='text-'], [class*='profile-']"))
                )
                print("✅ LinkedIn content detected")
                
            except Exception as e:
                print(f"⚠️  Timeout waiting for page content: {e}")
                # Continue anyway, might still be able to extract some data
            
            # Get page source and parse with BeautifulSoup
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Debug: Save page source for inspection
            with open(f"debug_page_{user_id}.html", "w", encoding="utf-8") as f:
                f.write(page_source)
            print(f"💾 Debug: Page source saved to debug_page_{user_id}.html")
            
            # Extract profile data
            profile_data = {
                'linkedin_id': user_id,
                'profile_url': profile_url,
                'full_name': self._extract_full_name(soup),
                'headline': self._extract_headline(soup),
                'location': self._extract_location(soup),
                'industry': self._extract_industry(soup),
                'summary': self._extract_summary(soup),
                'profile_picture_url': self._extract_profile_picture(soup),
                'about': self._extract_about_sections(soup),
                'experience': self._extract_experience(soup),
                'education': self._extract_education(soup),
                'projects': self._extract_projects(soup),
                'skills': self._extract_skills(soup),
                'certifications': self._extract_certifications(soup),
                'languages': self._extract_languages(soup),
                'volunteer_experience': self._extract_volunteer_experience(soup)
            }
            
            print(f"📊 Extracted data for {profile_data['full_name']}")
            return profile_data
            
        except Exception as e:
            print(f"Error scraping profile: {e}")
            # Return basic data structure even if scraping fails
            return {
                'linkedin_id': user_id,
                'profile_url': f"https://www.linkedin.com/in/{user_id}/",
                'error': str(e)
            }
    
    def _get_mock_profile_data(self, user_id: str) -> Dict[str, Any]:
        """Return mock profile data for testing when Chrome driver is not available"""
        return {
            'linkedin_id': user_id,
            'profile_url': f"https://www.linkedin.com/in/{user_id}/",
            'full_name': f"Mock User {user_id}",
            'headline': "Software Engineer (Mock Data)",
            'location': "San Francisco, CA (Mock)",
            'industry': "Technology (Mock)",
            'summary': "This is mock data for testing purposes. Install Chrome/Chromium for real scraping.",
            'profile_picture_url': "https://via.placeholder.com/150",
            'about': [{'content': 'Mock about section for testing', 'type': 'about'}],
            'experience': [{
                'title': 'Software Engineer (Mock)',
                'company': 'Mock Company Inc.',
                'location': 'San Francisco, CA',
                'duration': '2020 - Present',
                'description': 'Mock job description for testing',
                'start_date': '2020',
                'end_date': 'Present'
            }],
            'education': [{
                'school': 'Mock University',
                'degree': 'Bachelor of Science in Computer Science',
                'field_of_study': 'Computer Science',
                'start_date': '2016',
                'end_date': '2020',
                'description': 'Mock education description for testing'
            }],
            'projects': [{
                'title': 'Mock Project (Mock)',
                'description': 'Mock project description for testing',
                'url': 'https://example.com/mock-project'
            }],
            'skills': ['Python (Mock)', 'JavaScript (Mock)', 'React (Mock)'],
            'certifications': [{
                'name': 'Mock Certification (Mock)',
                'issuing_organization': 'Mock Organization',
                'issue_date': '2023',
                'expiration_date': '2025',
                'credential_id': 'MOCK-123'
            }],
            'languages': ['English (Mock)', 'Spanish (Mock)'],
            'volunteer_experience': [{
                'role': 'Mock Volunteer (Mock)',
                'organization': 'Mock Charity',
                'cause': 'Education',
                'start_date': '2022',
                'end_date': 'Present',
                'description': 'Mock volunteer work description'
            }]
        }
    
    def _extract_full_name(self, soup: BeautifulSoup) -> str:
        """Extract full name from profile"""
        try:
            # Try multiple selectors for name - updated for modern LinkedIn
            name_selectors = [
                'h1.text-heading-xlarge',
                '.text-heading-xlarge',
                'h1[class*="text-heading"]',
                '.pv-text-details__left-panel h1',
                '.profile-background-image__image h1',
                '[data-section="headline"] h1',
                'h1[class*="pv-top-card-section__name"]',
                '.pv-top-card-section__name',
                'h1[class*="profile-name"]',
                '.profile-name',
                # Generic selectors as fallback
                'h1',
                '.pv-top-card__name',
                '[class*="name"]'
            ]
            
            for selector in name_selectors:
                name_elem = soup.select_one(selector)
                if name_elem and name_elem.get_text(strip=True):
                    name = name_elem.get_text(strip=True)
                    if name and len(name) > 1:  # Ensure it's not just whitespace
                        print(f"✅ Found name: {name}")
                        return name
            
            # Try to find any text that looks like a name
            for elem in soup.find_all(['h1', 'h2', 'h3']):
                text = elem.get_text(strip=True)
                if text and len(text.split()) <= 4 and any(word.isalpha() for word in text.split()):
                    print(f"✅ Found potential name: {text}")
                    return text
            
            print("❌ Name not found with any selector")
            return "Name not found"
        except Exception as e:
            print(f"❌ Error extracting name: {e}")
            return "Name not found"
    
    def _extract_headline(self, soup: BeautifulSoup) -> str:
        """Extract headline from profile"""
        try:
            headline_selectors = [
                '.text-body-medium.break-words',
                '.pv-text-details__left-panel .text-body-medium',
                '.profile-background-image__image .text-body-medium',
                '[class*="text-body-medium"]',
                '.pv-text-details__left-panel .text-body-medium.break-words',
                '[data-section="headline"] .text-body-medium',
                '.pv-top-card__headline',
                '[class*="headline"]',
                '.profile-headline'
            ]
            
            for selector in headline_selectors:
                headline_elem = soup.select_one(selector)
                if headline_elem and headline_elem.get_text(strip=True):
                    headline = headline_elem.get_text(strip=True)
                    if headline and len(headline) > 5:  # Ensure it's substantial
                        print(f"✅ Found headline: {headline[:50]}...")
                        return headline
            
            # Try to find any text that looks like a headline
            for elem in soup.find_all(['p', 'div'], class_=lambda x: x and 'text-body' in x):
                text = elem.get_text(strip=True)
                if text and len(text) > 10 and len(text) < 200:
                    print(f"✅ Found potential headline: {text[:50]}...")
                    return text
            
            print("❌ Headline not found with any selector")
            return "Headline not found"
        except Exception as e:
            print(f"❌ Error extracting headline: {e}")
            return "Headline not found"
    
    def _extract_location(self, soup: BeautifulSoup) -> str:
        """Extract location from profile"""
        try:
            location_selectors = [
                '.pv-text-details__left-panel .text-body-small',
                '.profile-background-image__image .text-body-small',
                '[class*="text-body-small"]',
                '.pv-text-details__left-panel .text-body-small.break-words',
                '[data-section="location"] .text-body-small',
                '.pv-top-card__location',
                '[class*="location"]',
                '.profile-location'
            ]
            
            for selector in location_selectors:
                location_elem = soup.select_one(selector)
                if location_elem and location_elem.get_text(strip=True):
                    text = location_elem.get_text(strip=True)
                    if ',' in text or any(word in text.lower() for word in ['city', 'state', 'country', 'area']):
                        print(f"✅ Found location: {text}")
                        return text
            
            # Try to find any text that looks like a location
            for elem in soup.find_all(['p', 'div'], class_=lambda x: x and 'text-body-small' in x):
                text = elem.get_text(strip=True)
                if text and (',' in text or len(text.split()) <= 3):
                    print(f"✅ Found potential location: {text}")
                    return text
            
            print("❌ Location not found with any selector")
            return "Location not found"
        except Exception as e:
            print(f"❌ Error extracting location: {e}")
            return "Location not found"
    
    def _extract_industry(self, soup: BeautifulSoup) -> str:
        """Extract industry from profile"""
        try:
            # Look for industry information in various sections
            industry_selectors = [
                '.pv-text-details__left-panel .text-body-small',
                '.profile-background-image__image .text-body-small',
                '[data-section="industry"] .text-body-small',
                '.pv-top-card__industry',
                '[class*="industry"]'
            ]
            
            for selector in industry_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    text = elem.get_text(strip=True)
                    if any(word in text.lower() for word in ['technology', 'healthcare', 'finance', 'education', 'consulting', 'manufacturing', 'retail', 'media']):
                        print(f"✅ Found industry: {text}")
                        return text
            
            # Try to find any text that might be industry-related
            for elem in soup.find_all(['p', 'div'], class_=lambda x: x and 'text-body-small' in x):
                text = elem.get_text(strip=True)
                if text and any(word in text.lower() for word in ['sector', 'field', 'domain', 'industry']):
                    print(f"✅ Found potential industry: {text}")
                    return text
            
            print("❌ Industry not found with any selector")
            return "Industry not found"
        except Exception as e:
            print(f"❌ Error extracting industry: {e}")
            return "Industry not found"
    
    def _extract_summary(self, soup: BeautifulSoup) -> str:
        """Extract summary/about section"""
        try:
            summary_selectors = [
                '.pv-shared-text-with-see-more .visually-hidden',
                '.pv-shared-text-with-see-more span',
                '.pv-about__summary-text',
                '[class*="pv-about__summary"]',
                '.pv-about__summary .pv-shared-text-with-see-more',
                '[data-section="summary"] .pv-shared-text-with-see-more',
                '.about-section .pv-shared-text-with-see-more',
                '[class*="about"] [class*="text"]'
            ]
            
            for selector in summary_selectors:
                summary_elem = soup.select_one(selector)
                if summary_elem and summary_elem.get_text(strip=True):
                    summary = summary_elem.get_text(strip=True)
                    if summary and len(summary) > 20:  # Ensure it's substantial
                        print(f"✅ Found summary: {summary[:100]}...")
                        return summary
            
            # Try to find any text that looks like a summary
            for elem in soup.find_all(['p', 'div'], class_=lambda x: x and 'about' in x.lower()):
                text = elem.get_text(strip=True)
                if text and len(text) > 50:
                    print(f"✅ Found potential summary: {text[:100]}...")
                    return text
            
            print("❌ Summary not found with any selector")
            return "Summary not found"
        except Exception as e:
            print(f"❌ Error extracting summary: {e}")
            return "Summary not found"
    
    def _extract_profile_picture(self, soup: BeautifulSoup) -> str:
        """Extract profile picture URL"""
        try:
            img_selectors = [
                '.pv-top-card-profile-picture__image img',
                '.profile-picture img',
                '.profile-photo img',
                'img[alt*="profile"]',
                '.pv-top-card__photo img',
                '[class*="profile-picture"] img',
                '[class*="profile-photo"] img',
                'img[class*="profile"]'
            ]
            
            for selector in img_selectors:
                img_elem = soup.select_one(selector)
                if img_elem and img_elem.get('src'):
                    src = img_elem.get('src')
                    if src and not src.endswith('placeholder'):
                        print(f"✅ Found profile picture: {src[:50]}...")
                        return src
            
            # Try to find any image that might be a profile picture
            for img in soup.find_all('img'):
                src = img.get('src', '')
                alt = img.get('alt', '')
                if src and ('profile' in alt.lower() or 'photo' in alt.lower() or 'picture' in alt.lower()):
                    print(f"✅ Found potential profile picture: {src[:50]}...")
                    return src
            
            print("❌ Profile picture not found with any selector")
            return "Profile picture not found"
        except Exception as e:
            print(f"❌ Error extracting profile picture: {e}")
            return "Profile picture not found"
    
    def _extract_about_sections(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract about sections from profile"""
        try:
            about_sections = []
            
            # Look for about sections with various selectors
            about_selectors = [
                '.pv-about__summary .pv-shared-text-with-see-more',
                '[data-section="summary"] .pv-shared-text-with-see-more',
                '.about-section .pv-shared-text-with-see-more',
                '[class*="about"] [class*="text"]',
                '.pv-shared-text-with-see-more',
                '[class*="summary"]'
            ]
            
            for selector in about_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    text = elem.get_text(strip=True)
                    if text and len(text) > 20:
                        about_sections.append({
                            'content': text,
                            'type': 'about'
                        })
                        print(f"✅ Found about section: {text[:100]}...")
            
            # If no about sections found, try to find any substantial text
            if not about_sections:
                for elem in soup.find_all(['p', 'div'], class_=lambda x: x and ('about' in x.lower() or 'summary' in x.lower())):
                    text = elem.get_text(strip=True)
                    if text and len(text) > 50:
                        about_sections.append({
                            'content': text,
                            'type': 'about'
                        })
                        print(f"✅ Found potential about section: {text[:100]}...")
            
            if not about_sections:
                print("❌ No about sections found")
                about_sections = [{'content': 'No about information available', 'type': 'about'}]
            
            return about_sections
        except Exception as e:
            print(f"❌ Error extracting about sections: {e}")
            return [{'content': 'Error extracting about sections', 'type': 'error'}]
    
    def _extract_experience(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract work experience from profile"""
        try:
            experience_list = []
            
            # Look for experience sections with various selectors
            experience_selectors = [
                '.pv-position-entity',
                '[data-section="experience"] .pv-position-entity',
                '.experience-section .pv-position-entity',
                '[class*="experience"] [class*="position"]',
                '.pv-entity__summary-info',
                '[class*="position"]'
            ]
            
            for selector in experience_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    try:
                        # Extract title
                        title_elem = elem.select_one('.pv-entity__summary-info h3, .pv-entity__role-details-container h3, [class*="title"]')
                        title = title_elem.get_text(strip=True) if title_elem else "Title not found"
                        
                        # Extract company
                        company_elem = elem.select_one('.pv-entity__company-summary-info h3, .pv-entity__secondary-title, [class*="company"]')
                        company = company_elem.get_text(strip=True) if company_elem else "Company not found"
                        
                        # Extract location
                        location_elem = elem.select_one('.pv-entity__location, [class*="location"]')
                        location = location_elem.get_text(strip=True) if location_elem else "Location not found"
                        
                        # Extract duration
                        duration_elem = elem.select_one('.pv-entity__date-range, [class*="duration"], [class*="date"]')
                        duration = duration_elem.get_text(strip=True) if duration_elem else "Duration not found"
                        
                        # Extract description
                        desc_elem = elem.select_one('.pv-entity__description, [class*="description"]')
                        description = desc_elem.get_text(strip=True) if desc_elem else "Description not found"
                        
                        if title != "Title not found" or company != "Company not found":
                            experience = {
                                'title': title,
                                'company': company,
                                'location': location,
                                'duration': duration,
                                'description': description,
                                'start_date': 'Start date not found',
                                'end_date': 'End date not found'
                            }
                            experience_list.append(experience)
                            print(f"✅ Found experience: {title} at {company}")
                    except Exception as e:
                        print(f"⚠️  Error parsing individual experience: {e}")
                        continue
            
            # If no experience found, try to find any text that looks like experience
            if not experience_list:
                for elem in soup.find_all(['div', 'section'], class_=lambda x: x and 'experience' in x.lower()):
                    text = elem.get_text(strip=True)
                    if text and len(text) > 20:
                        experience_list.append({
                            'title': 'Experience found (details unclear)',
                            'company': 'Company not specified',
                            'location': 'Location not specified',
                            'duration': 'Duration not specified',
                            'description': text[:200] + '...' if len(text) > 200 else text,
                            'start_date': 'Start date not found',
                            'end_date': 'End date not found'
                        })
                        print(f"✅ Found potential experience section: {text[:100]}...")
            
            if not experience_list:
                print("❌ No experience found")
                experience_list = [{
                    'title': 'No experience information available',
                    'company': 'N/A',
                    'location': 'N/A',
                    'duration': 'N/A',
                    'description': 'No experience details available',
                    'start_date': 'N/A',
                    'end_date': 'N/A'
                }]
            
            return experience_list
        except Exception as e:
            print(f"❌ Error extracting experience: {e}")
            return [{
                'title': 'Error extracting experience',
                'company': 'Error',
                'location': 'Error',
                'duration': 'Error',
                'description': f'Error: {str(e)}',
                'start_date': 'Error',
                'end_date': 'Error'
            }]
    
    def _extract_education(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract education from profile"""
        try:
            education_list = []
            
            # Look for education sections with various selectors
            education_selectors = [
                '.pv-education-entity',
                '[data-section="education"] .pv-education-entity',
                '.education-section .pv-education-entity',
                '[class*="education"] [class*="entity"]',
                '.pv-entity__summary-info',
                '[class*="school"]'
            ]
            
            for selector in education_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    try:
                        # Extract school
                        school_elem = elem.select_one('.pv-entity__school-name, [class*="school"], h3')
                        school = school_elem.get_text(strip=True) if school_elem else "School not found"
                        
                        # Extract degree
                        degree_elem = elem.select_one('.pv-entity__degree-name, [class*="degree"]')
                        degree = degree_elem.get_text(strip=True) if degree_elem else "Degree not found"
                        
                        # Extract field of study
                        field_elem = elem.select_one('.pv-entity__comma-item, [class*="field"]')
                        field_of_study = field_elem.get_text(strip=True) if field_elem else "Field of study not found"
                        
                        # Extract dates
                        date_elem = elem.select_one('.pv-entity__dates, [class*="date"]')
                        dates = date_elem.get_text(strip=True) if date_elem else "Dates not found"
                        
                        # Extract description
                        desc_elem = elem.select_one('.pv-entity__description, [class*="description"]')
                        description = desc_elem.get_text(strip=True) if desc_elem else "Description not found"
                        
                        if school != "School not found":
                            education = {
                                'school': school,
                                'degree': degree,
                                'field_of_study': field_of_study,
                                'start_date': 'Start date not found',
                                'end_date': 'End date not found',
                                'description': description
                            }
                            education_list.append(education)
                            print(f"✅ Found education: {degree} from {school}")
                    except Exception as e:
                        print(f"⚠️  Error parsing individual education: {e}")
                        continue
            
            # If no education found, try to find any text that looks like education
            if not education_list:
                for elem in soup.find_all(['div', 'section'], class_=lambda x: x and 'education' in x.lower()):
                    text = elem.get_text(strip=True)
                    if text and len(text) > 20:
                        education_list.append({
                            'school': 'School found (details unclear)',
                            'degree': 'Degree not specified',
                            'field_of_study': 'Field not specified',
                            'start_date': 'Start date not found',
                            'end_date': 'End date not found',
                            'description': text[:200] + '...' if len(text) > 200 else text
                        })
                        print(f"✅ Found potential education section: {text[:100]}...")
            
            if not education_list:
                print("❌ No education found")
                education_list = [{
                    'school': 'No education information available',
                    'degree': 'N/A',
                    'field_of_study': 'N/A',
                    'start_date': 'N/A',
                    'end_date': 'N/A',
                    'description': 'No education details available'
                }]
            
            return education_list
        except Exception as e:
            print(f"❌ Error extracting education: {e}")
            return [{
                'school': 'Error extracting education',
                'degree': 'Error',
                'field_of_study': 'Error',
                'start_date': 'Error',
                'end_date': 'Error',
                'description': f'Error: {str(e)}'
            }]
    
    def _extract_projects(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract projects from profile"""
        try:
            projects_list = []
            
            # Look for project sections with various selectors
            project_selectors = [
                '.pv-accomplishment-entity',
                '[data-section="projects"] .pv-accomplishment-entity',
                '.projects-section .pv-accomplishment-entity',
                '[class*="project"] [class*="entity"]',
                '.pv-entity__summary-info',
                '[class*="accomplishment"]'
            ]
            
            for selector in project_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    try:
                        # Extract title
                        title_elem = elem.select_one('.pv-accomplishment-entity__title, [class*="title"], h3')
                        title = title_elem.get_text(strip=True) if title_elem else "Title not found"
                        
                        # Extract description
                        desc_elem = elem.select_one('.pv-accomplishment-entity__description, [class*="description"]')
                        description = desc_elem.get_text(strip=True) if desc_elem else "Description not found"
                        
                        # Extract URL
                        url_elem = elem.select_one('a[href]')
                        url = url_elem.get('href') if url_elem else "URL not found"
                        
                        if title != "Title not found":
                            project = {
                                'title': title,
                                'description': description,
                                'url': url
                            }
                            projects_list.append(project)
                            print(f"✅ Found project: {title}")
                    except Exception as e:
                        print(f"⚠️  Error parsing individual project: {e}")
                        continue
            
            # If no projects found, try to find any text that looks like projects
            if not projects_list:
                for elem in soup.find_all(['div', 'section'], class_=lambda x: x and 'project' in x.lower()):
                    text = elem.get_text(strip=True)
                    if text and len(text) > 20:
                        projects_list.append({
                            'title': 'Project found (details unclear)',
                            'description': text[:200] + '...' if len(text) > 200 else text,
                            'url': 'URL not specified'
                        })
                        print(f"✅ Found potential project section: {text[:100]}...")
            
            if not projects_list:
                print("❌ No projects found")
                projects_list = [{
                    'title': 'No project information available',
                    'description': 'No project details available',
                    'url': 'N/A'
                }]
            
            return projects_list
        except Exception as e:
            print(f"❌ Error extracting projects: {e}")
            return [{
                'title': 'Error extracting projects',
                'description': f'Error: {str(e)}',
                'url': 'Error'
            }]
    
    def _extract_skills(self, soup: BeautifulSoup) -> List[str]:
        """Extract skills from profile"""
        try:
            skills_list = []
            
            # Look for skills sections with various selectors
            skills_selectors = [
                '.pv-skill-category-entity__name-text',
                '[data-section="skills"] .pv-skill-category-entity__name-text',
                '.skills-section .pv-skill-category-entity__name-text',
                '[class*="skill"] [class*="name"]',
                '.pv-skill-category-entity',
                '[class*="skill"]'
            ]
            
            for selector in skills_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    skill_text = elem.get_text(strip=True)
                    if skill_text and len(skill_text) > 1:
                        skills_list.append(skill_text)
                        print(f"✅ Found skill: {skill_text}")
            
            # If no skills found, try to find any text that looks like skills
            if not skills_list:
                for elem in soup.find_all(['div', 'section'], class_=lambda x: x and 'skill' in x.lower()):
                    text = elem.get_text(strip=True)
                    if text and len(text) > 2 and len(text) < 50:
                        skills_list.append(text)
                        print(f"✅ Found potential skill: {text}")
            
            if not skills_list:
                print("❌ No skills found")
                skills_list = ['No skills information available']
            
            return skills_list
        except Exception as e:
            print(f"❌ Error extracting skills: {e}")
            return [f'Error extracting skills: {str(e)}']
    
    def _extract_certifications(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract certifications from profile"""
        try:
            certifications_list = []
            
            # Look for certification sections with various selectors
            cert_selectors = [
                '.pv-accomplishment-entity',
                '[data-section="certifications"] .pv-accomplishment-entity',
                '.certifications-section .pv-accomplishment-entity',
                '[class*="certification"] [class*="entity"]',
                '.pv-entity__summary-info',
                '[class*="accomplishment"]'
            ]
            
            for selector in cert_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    try:
                        # Extract name
                        name_elem = elem.select_one('.pv-accomplishment-entity__title, [class*="title"], h3')
                        name = name_elem.get_text(strip=True) if name_elem else "Name not found"
                        
                        # Extract organization
                        org_elem = elem.select_one('.pv-accomplishment-entity__subtitle, [class*="organization"]')
                        organization = org_elem.get_text(strip=True) if org_elem else "Organization not found"
                        
                        # Extract dates
                        date_elem = elem.select_one('.pv-accomplishment-entity__date, [class*="date"]')
                        dates = date_elem.get_text(strip=True) if date_elem else "Dates not found"
                        
                        # Extract credential ID
                        id_elem = elem.select_one('.pv-accomplishment-entity__credential-id, [class*="credential"]')
                        credential_id = id_elem.get_text(strip=True) if id_elem else "Credential ID not found"
                        
                        if name != "Name not found":
                            certification = {
                                'name': name,
                                'issuing_organization': organization,
                                'issue_date': 'Issue date not found',
                                'expiration_date': 'Expiration date not found',
                                'credential_id': credential_id
                            }
                            certifications_list.append(certification)
                            print(f"✅ Found certification: {name}")
                    except Exception as e:
                        print(f"⚠️  Error parsing individual certification: {e}")
                        continue
            
            # If no certifications found, try to find any text that looks like certifications
            if not certifications_list:
                for elem in soup.find_all(['div', 'section'], class_=lambda x: x and 'certification' in x.lower()):
                    text = elem.get_text(strip=True)
                    if text and len(text) > 20:
                        certifications_list.append({
                            'name': 'Certification found (details unclear)',
                            'issuing_organization': 'Organization not specified',
                            'issue_date': 'Issue date not found',
                            'expiration_date': 'Expiration date not found',
                            'credential_id': 'Credential ID not found'
                        })
                        print(f"✅ Found potential certification section: {text[:100]}...")
            
            if not certifications_list:
                print("❌ No certifications found")
                certifications_list = [{
                    'name': 'No certification information available',
                    'issuing_organization': 'N/A',
                    'issue_date': 'N/A',
                    'expiration_date': 'N/A',
                    'credential_id': 'N/A'
                }]
            
            return certifications_list
        except Exception as e:
            print(f"❌ Error extracting certifications: {e}")
            return [{
                'name': 'Error extracting certifications',
                'issuing_organization': 'Error',
                'issue_date': 'Error',
                'expiration_date': 'Error',
                'credential_id': f'Error: {str(e)}'
            }]
    
    def _extract_languages(self, soup: BeautifulSoup) -> List[str]:
        """Extract languages from profile"""
        try:
            languages_list = []
            
            # Look for language sections with various selectors
            language_selectors = [
                '.pv-accomplishment-entity__title',
                '[data-section="languages"] .pv-accomplishment-entity__title',
                '.languages-section .pv-accomplishment-entity__title',
                '[class*="language"] [class*="title"]',
                '.pv-accomplishment-entity',
                '[class*="language"]'
            ]
            
            for selector in language_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    language_text = elem.get_text(strip=True)
                    if language_text and len(language_text) > 1:
                        languages_list.append(language_text)
                        print(f"✅ Found language: {language_text}")
            
            # If no languages found, try to find any text that looks like languages
            if not languages_list:
                for elem in soup.find_all(['div', 'section'], class_=lambda x: x and 'language' in x.lower()):
                    text = elem.get_text(strip=True)
                    if text and len(text) > 2 and len(text) < 30:
                        languages_list.append(text)
                        print(f"✅ Found potential language: {text}")
            
            if not languages_list:
                print("❌ No languages found")
                languages_list = ['No language information available']
            
            return languages_list
        except Exception as e:
            print(f"❌ Error extracting languages: {e}")
            return [f'Error extracting languages: {str(e)}']
    
    def _extract_volunteer_experience(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract volunteer experience from profile"""
        try:
            volunteer_list = []
            
            # Look for volunteer sections with various selectors
            volunteer_selectors = [
                '.pv-position-entity',
                '[data-section="volunteer"] .pv-position-entity',
                '.volunteer-section .pv-position-entity',
                '[class*="volunteer"] [class*="position"]',
                '.pv-entity__summary-info',
                '[class*="volunteer"]'
            ]
            
            for selector in volunteer_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    try:
                        # Extract role
                        role_elem = elem.select_one('.pv-entity__summary-info h3, .pv-entity__role-details-container h3, [class*="title"]')
                        role = role_elem.get_text(strip=True) if role_elem else "Role not found"
                        
                        # Extract organization
                        org_elem = elem.select_one('.pv-entity__company-summary-info h3, .pv-entity__secondary-title, [class*="organization"]')
                        organization = org_elem.get_text(strip=True) if org_elem else "Organization not found"
                        
                        # Extract cause
                        cause_elem = elem.select_one('.pv-entity__cause, [class*="cause"]')
                        cause = cause_elem.get_text(strip=True) if cause_elem else "Cause not found"
                        
                        # Extract dates
                        date_elem = elem.select_one('.pv-entity__date-range, [class*="duration"], [class*="date"]')
                        dates = date_elem.get_text(strip=True) if date_elem else "Dates not found"
                        
                        # Extract description
                        desc_elem = elem.select_one('.pv-entity__description, [class*="description"]')
                        description = desc_elem.get_text(strip=True) if desc_elem else "Description not found"
                        
                        if role != "Role not found" or organization != "Organization not found":
                            volunteer = {
                                'role': role,
                                'organization': organization,
                                'cause': cause,
                                'start_date': 'Start date not found',
                                'end_date': 'End date not found',
                                'description': description
                            }
                            volunteer_list.append(volunteer)
                            print(f"✅ Found volunteer experience: {role} at {organization}")
                    except Exception as e:
                        print(f"⚠️  Error parsing individual volunteer experience: {e}")
                        continue
            
            # If no volunteer experience found, try to find any text that looks like volunteer work
            if not volunteer_list:
                for elem in soup.find_all(['div', 'section'], class_=lambda x: x and 'volunteer' in x.lower()):
                    text = elem.get_text(strip=True)
                    if text and len(text) > 20:
                        volunteer_list.append({
                            'role': 'Volunteer role found (details unclear)',
                            'organization': 'Organization not specified',
                            'cause': 'Cause not specified',
                            'start_date': 'Start date not found',
                            'end_date': 'End date not found',
                            'description': text[:200] + '...' if len(text) > 200 else text
                        })
                        print(f"✅ Found potential volunteer section: {text[:100]}...")
            
            if not volunteer_list:
                print("❌ No volunteer experience found")
                volunteer_list = [{
                    'role': 'No volunteer experience information available',
                    'organization': 'N/A',
                    'cause': 'N/A',
                    'start_date': 'N/A',
                    'end_date': 'N/A',
                    'description': 'No volunteer experience details available'
                }]
            
            return volunteer_list
        except Exception as e:
            print(f"❌ Error extracting volunteer experience: {e}")
            return [{
                'role': 'Error extracting volunteer experience',
                'organization': 'Error',
                'cause': 'Error',
                'start_date': 'Error',
                'end_date': 'Error',
                'description': f'Error: {str(e)}'
            }]
    
    def close(self):
        """Close the Chrome driver"""
        if self.driver:
            try:
                self.driver.quit()
                print("✅ Chrome driver closed successfully")
            except Exception as e:
                print(f"⚠️  Error closing Chrome driver: {e}")
        else:
            print("ℹ️  No Chrome driver to close") 