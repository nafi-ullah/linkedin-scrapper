#!/usr/bin/env python3
"""
Test script to check Chrome driver setup and diagnose issues
"""

import os
import platform
import subprocess
import shutil
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

def check_system_info():
    """Check system information"""
    print("🔍 System Information")
    print("=====================")
    print(f"OS: {platform.system()}")
    print(f"Architecture: {platform.machine()}")
    print(f"Python version: {platform.python_version()}")
    print(f"Current working directory: {os.getcwd()}")
    print()

def check_chrome_availability():
    """Check if Chrome/Chromium is available"""
    print("🔍 Chrome/Chromium Availability")
    print("===============================")
    
    chrome_paths = [
        "google-chrome",
        "chromium-browser", 
        "chromium",
        "chrome"
    ]
    
    available_browsers = []
    for browser in chrome_paths:
        path = shutil.which(browser)
        if path:
            available_browsers.append((browser, path))
            print(f"✅ Found {browser}: {path}")
            
            # Check if it's executable
            if os.access(path, os.X_OK):
                print(f"   ✅ Executable")
            else:
                print(f"   ❌ Not executable")
                
            # Check version
            try:
                result = subprocess.run([path, "--version"], 
                                     capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    print(f"   📋 Version: {result.stdout.strip()}")
                else:
                    print(f"   ❌ Version check failed: {result.stderr}")
            except Exception as e:
                print(f"   ❌ Version check error: {e}")
        else:
            print(f"❌ {browser}: Not found")
    
    print()
    return available_browsers

def check_webdriver_manager():
    """Check webdriver-manager setup"""
    print("🔍 WebDriver Manager Setup")
    print("==========================")
    
    try:
        # Set environment variables for architecture
        system_arch = platform.machine()
        print(f"System architecture: {system_arch}")
        
        if system_arch == "x86_64":
            os.environ["WDM_ARCHITECTURE"] = "64"
            print("Set WDM_ARCHITECTURE=64")
        elif system_arch == "aarch64":
            os.environ["WDM_ARCHITECTURE"] = "arm64"
            print("Set WDM_ARCHITECTURE=arm64")
        
        # Check webdriver-manager version
        try:
            import webdriver_manager
            print(f"WebDriver Manager version: {webdriver_manager.__version__}")
        except AttributeError:
            print("WebDriver Manager version: Unknown")
        
        # Try to install ChromeDriver
        print("Attempting to install ChromeDriver...")
        driver_path = ChromeDriverManager().install()
        print(f"✅ ChromeDriver installed at: {driver_path}")
        
        # Check if the driver is executable
        if os.access(driver_path, os.X_OK):
            print("✅ ChromeDriver is executable")
        else:
            print("❌ ChromeDriver is not executable")
            # Try to make it executable
            try:
                os.chmod(driver_path, 0o755)
                print("✅ Made ChromeDriver executable")
            except Exception as e:
                print(f"❌ Failed to make ChromeDriver executable: {e}")
        
        return driver_path
        
    except Exception as e:
        print(f"❌ WebDriver Manager failed: {e}")
        return None

def test_chrome_driver(driver_path=None):
    """Test Chrome driver setup"""
    print("🔍 Chrome Driver Test")
    print("=====================")
    
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-plugins")
    
    # Try multiple methods
    methods = []
    
    if driver_path:
        methods.append(("Custom path", lambda: webdriver.Chrome(service=Service(driver_path), options=chrome_options)))
    
    methods.extend([
        ("System chromedriver", lambda: webdriver.Chrome(options=chrome_options)),
        ("WebDriver Manager", lambda: webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options))
    ])
    
    for method_name, method_func in methods:
        try:
            print(f"Testing {method_name}...")
            driver = method_func()
            print(f"✅ {method_name} successful!")
            
            # Test basic functionality
            driver.get("https://www.google.com")
            title = driver.title
            print(f"   📄 Page title: {title}")
            
            driver.quit()
            print(f"   ✅ Driver closed successfully")
            return True
            
        except Exception as e:
            print(f"❌ {method_name} failed: {e}")
            continue
    
    print("❌ All Chrome driver methods failed")
    return False

def main():
    """Main test function"""
    print("🚀 Chrome Driver Test Suite")
    print("============================")
    print()
    
    check_system_info()
    available_browsers = check_chrome_availability()
    driver_path = check_webdriver_manager()
    
    if available_browsers:
        print("✅ Chrome/Chromium browsers are available")
    else:
        print("❌ No Chrome/Chromium browsers found")
        print("   Please install one first:")
        print("   - Ubuntu/Debian: sudo apt install chromium-browser")
        print("   - CentOS/RHEL: sudo yum install chromium")
    
    if driver_path:
        print("✅ ChromeDriver installation successful")
    else:
        print("❌ ChromeDriver installation failed")
    
    print()
    success = test_chrome_driver(driver_path)
    
    print()
    if success:
        print("🎉 Chrome driver test completed successfully!")
    else:
        print("💥 Chrome driver test failed!")
        print("   Check the errors above and fix the issues")

if __name__ == "__main__":
    main() 