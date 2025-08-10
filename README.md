# LinkedIn Profile Scraper API

A FastAPI-based web service that scrapes LinkedIn profiles using free tools (BeautifulSoup and Selenium) and stores the data in SQLite database.

## Features

- **FastAPI Backend**: Modern, fast web framework for building APIs
- **LinkedIn Scraping**: Uses BeautifulSoup and Selenium for web scraping
- **SQLite Database**: Stores profile data in organized tables
- **Comprehensive Data Extraction**: Captures all major LinkedIn profile sections
- **RESTful API**: Clean endpoints for scraping and retrieving profiles

## Database Schema

The application creates the following tables:

- **user_profiles**: Main profile information (name, headline, location, etc.)
- **about_sections**: About and summary sections
- **experiences**: Work experience entries
- **education**: Educational background
- **projects**: Project portfolios
- **skills**: Skills and endorsements
- **certifications**: Professional certifications
- **languages**: Language proficiencies
- **volunteer_experience**: Volunteer work

## Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd basic_scrapy_spider
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Install Chrome/Chromium** (required for Selenium):
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install chromium-browser

# CentOS/RHEL
sudo yum install chromium

# macOS
brew install --cask google-chrome
```

## Usage

### Starting the API Server

```bash
python main.py
```

The server will start on `http://localhost:8000`

### API Endpoints

#### 1. Scrape LinkedIn Profile
**POST** `/scrape-linkedin`

Request body:
```json
{
    "user_id": "john-doe-123"
}
```

Response:
```json
{
    "message": "Profile scraped and stored successfully",
    "user_id": "john-doe-123",
    "data": {
        "linkedin_id": "john-doe-123",
        "full_name": "John Doe",
        "headline": "Software Engineer at Tech Corp",
        "location": "San Francisco, CA",
        "industry": "Technology",
        "summary": "Experienced software engineer...",
        "experience": [...],
        "education": [...],
        "skills": [...],
        ...
    }
}
```

#### 2. Get Stored Profile
**GET** `/profile/{user_id}`

Returns the stored profile data for the specified LinkedIn user ID.

#### 3. API Documentation
**GET** `/docs`

Interactive API documentation (Swagger UI) at `http://localhost:8000/docs`

## Configuration

### Environment Variables

You can customize the following settings:

- **Database Path**: Modify `db_path` in `DatabaseManager` class
- **Chrome Options**: Adjust Chrome driver options in `LinkedInScraper.setup_driver()`
- **Scraping Delays**: Modify delay values in `scrape_profile()` method

### Chrome Driver Options

The scraper uses headless Chrome with the following optimizations:
- Disabled images and CSS for faster loading
- Random delays to avoid detection
- Custom user agent
- No-sandbox mode for containerized environments

## Scraping Strategy

The scraper uses a combination of techniques:

1. **Selenium WebDriver**: For JavaScript-rendered content
2. **BeautifulSoup**: For HTML parsing and data extraction
3. **Multiple Selectors**: Fallback selectors for different LinkedIn layouts
4. **Error Handling**: Graceful fallbacks when data is not found
5. **Rate Limiting**: Random delays to avoid being blocked

## Data Structure

Each LinkedIn profile is stored with the following structure:

```python
{
    "linkedin_id": "unique-identifier",
    "full_name": "Full Name",
    "headline": "Professional Title",
    "location": "City, State/Country",
    "industry": "Industry Name",
    "summary": "Profile Summary",
    "profile_picture_url": "Image URL",
    "profile_url": "LinkedIn Profile URL",
    "about": [{"content": "...", "type": "about"}],
    "experience": [{"title": "...", "company": "...", ...}],
    "education": [{"school": "...", "degree": "...", ...}],
    "projects": [{"title": "...", "description": "...", ...}],
    "skills": [{"name": "...", "type": "..."}],
    "certifications": [{"name": "...", "issuing_organization": "...", ...}],
    "languages": [{"language": "...", "proficiency": "..."}],
    "volunteer_experience": [{"role": "...", "organization": "...", ...}]
}
```

## Error Handling

The application includes comprehensive error handling:

- **Scraping Errors**: Returns error details in the response
- **Database Errors**: Rollback transactions on failure
- **Network Errors**: Graceful handling of connection issues
- **Missing Data**: Fallback values for unavailable information

## Limitations

- **LinkedIn Terms of Service**: Web scraping may violate LinkedIn's ToS
- **Rate Limiting**: LinkedIn may block requests if too frequent
- **Layout Changes**: LinkedIn's HTML structure may change, breaking selectors
- **Authentication**: Some profiles may require login to access

## Legal Considerations

⚠️ **Important**: Web scraping LinkedIn profiles may violate their Terms of Service. This tool is for educational purposes only. Users are responsible for:

- Complying with LinkedIn's ToS
- Respecting robots.txt files
- Implementing appropriate rate limiting
- Obtaining necessary permissions

## Troubleshooting

### Common Issues

1. **Chrome Driver Not Found**:
   - Install Chrome/Chromium browser
   - Check ChromeDriverManager installation

2. **Scraping Fails**:
   - Verify LinkedIn profile URL is accessible
   - Check internet connection
   - Review Chrome driver logs

3. **Database Errors**:
   - Ensure write permissions in the directory
   - Check SQLite installation

### Debug Mode

To enable debug mode, modify the Chrome options in `linkedin_scraper.py`:

```python
# Remove or comment out this line:
# chrome_options.add_argument("--headless")
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational purposes. Please ensure compliance with all applicable laws and terms of service.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation at `/docs`
3. Check the logs for error details
4. Verify your LinkedIn profile URL is accessible 