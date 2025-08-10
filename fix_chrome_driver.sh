#!/bin/bash

echo "🔧 Fixing Chrome Driver Issues"
echo "=============================="

# Check if we're in the right directory
if [ ! -f "linkedin_scraper.py" ]; then
    echo "❌ Please run this script from the project directory"
    exit 1
fi

echo "📋 Current system information:"
echo "OS: $(uname -s)"
echo "Architecture: $(uname -m)"
echo "Current directory: $(pwd)"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to install Chrome/Chromium
install_chrome() {
    if command_exists apt-get; then
        echo "📦 Installing chromium-browser via apt..."
        sudo apt-get update
        sudo apt-get install -y chromium-browser
    elif command_exists yum; then
        echo "📦 Installing chromium via yum..."
        sudo yum install -y chromium
    elif command_exists brew; then
        echo "📦 Installing Google Chrome via Homebrew..."
        brew install --cask google-chrome
    else
        echo "❌ No supported package manager found"
        return 1
    fi
}

# Function to fix webdriver-manager cache
fix_webdriver_cache() {
    echo "🧹 Cleaning webdriver-manager cache..."
    
    # Remove webdriver-manager cache
    if [ -d "$HOME/.wdm" ]; then
        echo "Removing webdriver-manager cache..."
        rm -rf "$HOME/.wdm"
    fi
    
    # Remove any existing chromedriver
    if command_exists chromedriver; then
        echo "Removing existing chromedriver..."
        sudo rm -f $(which chromedriver)
    fi
    
    echo "✅ Cache cleaned"
}

# Function to install chromedriver manually
install_chromedriver_manual() {
    echo "📥 Installing chromedriver manually..."
    
    # Detect architecture
    ARCH=$(uname -m)
    if [ "$ARCH" = "x86_64" ]; then
        CHROME_DRIVER_ARCH="linux64"
    elif [ "$ARCH" = "aarch64" ]; then
        CHROME_DRIVER_ARCH="linux64"  # ChromeDriver doesn't have ARM64 version yet
    else
        echo "❌ Unsupported architecture: $ARCH"
        return 1
    fi
    
    # Get latest chromedriver version
    CHROME_DRIVER_VERSION=$(curl -s https://chromedriver.storage.googleapis.com/LATEST_RELEASE)
    echo "Latest ChromeDriver version: $CHROME_DRIVER_VERSION"
    
    # Download and install
    DOWNLOAD_URL="https://chromedriver.storage.googleapis.com/$CHROME_DRIVER_VERSION/chromedriver_$CHROME_DRIVER_ARCH.zip"
    echo "Downloading from: $DOWNLOAD_URL"
    
    # Create temp directory
    TEMP_DIR=$(mktemp -d)
    cd "$TEMP_DIR"
    
    # Download
    if curl -L -o chromedriver.zip "$DOWNLOAD_URL"; then
        echo "✅ Download successful"
        
        # Extract
        unzip -q chromedriver.zip
        chmod +x chromedriver
        
        # Install to system
        sudo mv chromedriver /usr/local/bin/
        echo "✅ ChromeDriver installed to /usr/local/bin/chromedriver"
        
        # Verify
        if command_exists chromedriver; then
            echo "✅ ChromeDriver verification successful"
            chromedriver --version
        else
            echo "❌ ChromeDriver verification failed"
        fi
    else
        echo "❌ Download failed"
    fi
    
    # Cleanup
    cd - > /dev/null
    rm -rf "$TEMP_DIR"
}

# Function to test Chrome setup
test_chrome_setup() {
    echo "🧪 Testing Chrome setup..."
    
    # Test if Chrome/Chromium is available
    if command_exists google-chrome; then
        echo "✅ Google Chrome found: $(which google-chrome)"
        google-chrome --version
    elif command_exists chromium-browser; then
        echo "✅ Chromium found: $(which chromium-browser)"
        chromium-browser --version
    elif command_exists chromium; then
        echo "✅ Chromium found: $(which chromium)"
        chromium --version
    else
        echo "❌ No Chrome/Chromium found"
        return 1
    fi
    
    # Test if chromedriver is available
    if command_exists chromedriver; then
        echo "✅ ChromeDriver found: $(which chromedriver)"
        chromedriver --version
    else
        echo "❌ ChromeDriver not found"
        return 1
    fi
    
    return 0
}

# Main execution
echo "🔍 Checking current Chrome setup..."
if test_chrome_setup; then
    echo "✅ Chrome setup looks good!"
else
    echo "⚠️  Chrome setup has issues, attempting to fix..."
    
    # Install Chrome/Chromium if not available
    if ! command_exists google-chrome && ! command_exists chromium-browser && ! command_exists chromium; then
        echo "📥 Installing Chrome/Chromium..."
        if install_chrome; then
            echo "✅ Chrome/Chromium installed"
        else
            echo "❌ Failed to install Chrome/Chromium"
        fi
    fi
    
    # Fix webdriver-manager cache
    fix_webdriver_cache
    
    # Install chromedriver manually if needed
    if ! command_exists chromedriver; then
        echo "📥 Installing ChromeDriver manually..."
        if install_chromedriver_manual; then
            echo "✅ ChromeDriver installed manually"
        else
            echo "❌ Failed to install ChromeDriver manually"
        fi
    fi
    
    # Test again
    echo "🧪 Testing Chrome setup after fixes..."
    if test_chrome_setup; then
        echo "✅ Chrome setup fixed successfully!"
    else
        echo "❌ Chrome setup still has issues"
        echo "   You may need to install manually or check system requirements"
    fi
fi

echo ""
echo "🚀 Next steps:"
echo "1. Run: python3 test_chrome_driver.py"
echo "2. Run: python3 test_linkedin_scraper.py"
echo "3. Run: python3 main.py"
echo ""
echo "If you still have issues, check the error messages above and:"
echo "- Ensure you have sufficient disk space"
echo "- Check if your system supports the Chrome version"
echo "- Try running with sudo if permission issues occur" 