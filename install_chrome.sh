#!/bin/bash

echo "🔧 Installing Chrome/Chromium for LinkedIn Scraper..."
echo "=================================================="

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    if command -v apt-get &> /dev/null; then
        # Ubuntu/Debian
        echo "📦 Detected Ubuntu/Debian system"
        echo "🔄 Updating package list..."
        sudo apt-get update
        
        echo "📥 Installing chromium-browser..."
        sudo apt-get install -y chromium-browser
        
        if command -v chromium-browser &> /dev/null; then
            echo "✅ chromium-browser installed successfully!"
            echo "   Path: $(which chromium-browser)"
        else
            echo "❌ Failed to install chromium-browser"
        fi
        
    elif command -v yum &> /dev/null; then
        # CentOS/RHEL
        echo "📦 Detected CentOS/RHEL system"
        echo "📥 Installing chromium..."
        sudo yum install -y chromium
        
        if command -v chromium &> /dev/null; then
            echo "✅ chromium installed successfully!"
            echo "   Path: $(which chromium)"
        else
            echo "❌ Failed to install chromium"
        fi
        
    else
        echo "❌ Unsupported Linux distribution"
        echo "   Please install Chrome/Chromium manually"
    fi
    
elif [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    echo "📦 Detected macOS system"
    if command -v brew &> /dev/null; then
        echo "📥 Installing Google Chrome..."
        brew install --cask google-chrome
        
        if command -v google-chrome &> /dev/null; then
            echo "✅ Google Chrome installed successfully!"
            echo "   Path: $(which google-chrome)"
        else
            echo "❌ Failed to install Google Chrome"
        fi
    else
        echo "❌ Homebrew not found. Please install Homebrew first:"
        echo "   /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
    fi
    
else
    echo "❌ Unsupported operating system: $OSTYPE"
    echo "   Please install Chrome/Chromium manually"
fi

echo ""
echo "🔍 Checking available browsers..."
echo "=================================="

# Check what browsers are now available
chrome_paths=("google-chrome" "chromium-browser" "chromium" "chrome")
available_browsers=()

for browser in "${chrome_paths[@]}"; do
    if command -v "$browser" &> /dev/null; then
        available_browsers+=("$browser")
        echo "✅ Found $browser: $(which "$browser")"
    fi
done

if [ ${#available_browsers[@]} -eq 0 ]; then
    echo "❌ No Chrome/Chromium browsers found"
    echo "   The scraper will use mock data for testing"
else
    echo ""
    echo "🎉 Installation complete! You can now run the LinkedIn scraper:"
    echo "   python3 main.py"
fi 