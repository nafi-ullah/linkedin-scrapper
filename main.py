from dotenv import load_dotenv
import os
# Load environment variables from .env file
load_dotenv()
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from linkedin_scraper import LinkedInScraper
from database import DatabaseManager
from config import Config
import asyncio

app = FastAPI(title="LinkedIn Profile Scraper", version="1.0.0")

# Initialize database
db_manager = DatabaseManager()
db_manager.create_tables()

# Initialize scraper
try:
    # Use non-headless mode for better debugging and to handle checkpoint challenges
    scraper = LinkedInScraper(headless=False)
    print("✅ LinkedIn scraper initialized successfully (non-headless mode)")
except Exception as e:
    print(f"⚠️  LinkedIn scraper initialization failed: {e}")
    print("   The API will still work but will return mock data")
    scraper = None

class LinkedInRequest(BaseModel):
    user_id: str
    email: str = os.getenv("LOGIN_EMAIL")
    password: str = os.getenv("LOGIN_PASSWORD")

@app.post("/scrape-linkedin")
async def scrape_linkedin_profile(request: LinkedInRequest):
    try:
        if scraper is None:
            raise HTTPException(
                status_code=503, 
                detail="LinkedIn scraper not available. Please install Chrome/Chromium browser."
            )
        
        # Scrape LinkedIn profile
        profile_data = await scraper.scrape_profile(
            request.user_id, 
            request.email, 
            request.password
        )
        
        # Store in database
        user_id = db_manager.store_profile(profile_data)
        
        return {
            "message": "Profile scraped and stored successfully",
            "user_id": user_id,
            "data": profile_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/profile/{user_id}")
async def get_profile(user_id: str):
    try:
        profile = db_manager.get_profile(user_id)
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        return profile
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "LinkedIn Profile Scraper API"}

if __name__ == "__main__":
    uvicorn.run(
        app, 
        host=Config.API_HOST, 
        port=Config.API_PORT,
        log_level="info" if Config.API_DEBUG else "warning"
    ) 