#!/bin/bash

echo "🚀 Starting LinkedIn Profile Scraper API..."
echo "=========================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip first."
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

# Check if Chrome/Chromium is installed
if ! command -v google-chrome &> /dev/null && ! command -v chromium-browser &> /dev/null && ! command -v chromium &> /dev/null; then
    echo "⚠️  Chrome/Chromium not found. Please install it for Selenium to work."
    echo "   Ubuntu/Debian: sudo apt install chromium-browser"
    echo "   CentOS/RHEL: sudo yum install chromium"
    echo "   macOS: brew install --cask google-chrome"
    echo ""
    echo "   Continuing anyway, but scraping may fail..."
fi

# Create database directory if it doesn't exist
mkdir -p data

echo "✅ Dependencies installed successfully!"
echo ""
echo "🌐 Starting FastAPI server..."
echo "   Server will be available at: http://localhost:8000"
echo "   API Documentation: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the FastAPI application
python3 main.py 