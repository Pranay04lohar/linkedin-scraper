# LinkedIn Profile Scraper

A Python-based LinkedIn profile scraper with built-in anti-detection features that extracts profile data from multiple LinkedIn profiles and exports it to structured CSV files.

## Features

- **Automated Data Extraction**: Scrapes multiple LinkedIn profiles in a single run
- **Anti-Detection System**: Built-in features to avoid detection including:
  - Browser fingerprint randomization
  - Random user agent rotation
  - Intelligent delay system (2-5 seconds between profiles)
  - Proxy support (optional)
- **Structured Data Export**: Automatically exports data to three CSV files:
  - `profiles.csv` - Basic profile information
  - `experiences.csv` - Work experience history
  - `educations.csv` - Educational background
- **Error Handling**: Gracefully handles failures and continues with next profiles
- **Progress Tracking**: Real-time terminal output showing scraping progress

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd linkedin-scraper
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install ChromeDriver (if not already installed):
   - Download from [ChromeDriver Downloads](https://chromedriver.chromium.org/)
   - Or set `CHROMEDRIVER` environment variable to your ChromeDriver path

## Usage

1. Open `scrape_person_with_anti_detection.py` and add LinkedIn profile URLs to the `profile_urls` list:
```python
profile_urls = [
    "https://www.linkedin.com/in/profile1/",
    "https://www.linkedin.com/in/profile2/",
    # Add more URLs here
]
```

2. Run the script:
```bash
python scrape_person_with_anti_detection.py
```

3. Enter your LinkedIn credentials when prompted (or set `LINKEDIN_USER` and `LINKEDIN_PASSWORD` environment variables)

4. The script will:
   - Initialize browser with anti-detection features
   - Log in to LinkedIn
   - Process each profile sequentially
   - Export data to CSV files in the `data/` folder after each profile
   - Display progress and summary in the terminal

## Project Structure

```
linkedin-scraper/
├── scrape_person_with_anti_detection.py  # Main script (orchestration)
├── csv_exporter.py                        # CSV export functionality
├── profile_scraper/
│   ├── __init__.py                        # Module initialization
│   ├── person.py                          # Core scraping logic
│   ├── objects.py                         # Data models (Experience, Education, etc.)
│   ├── actions.py                         # Login functionality
│   └── anti_detection.py                 # Anti-detection features
├── data/                                  # Output CSV files
│   ├── profiles.csv
│   ├── experiences.csv
│   └── educations.csv
└── requirements.txt                       # Python dependencies
```

## Data Flow

The data flows through the system as follows:

1. **Input**: LinkedIn profile URLs in `scrape_person_with_anti_detection.py`
2. **Extraction**: `profile_scraper/person.py` navigates to profiles and extracts data using Selenium
3. **Structuring**: Data is stored in Person objects with Experience and Education objects (from `objects.py`)
4. **Export**: `csv_exporter.py` transforms Person objects into CSV format
5. **Output**: Three CSV files in the `data/` folder

### File Dependencies

- `scrape_person_with_anti_detection.py` → imports from `profile_scraper/person.py` and `csv_exporter.py`
- `profile_scraper/person.py` → uses `objects.py` (data models), `anti_detection.py` (browser setup), `actions.py` (authentication)
- `csv_exporter.py` → reads Person objects and writes to CSV files

## Output Format

### profiles.csv
One row per profile with: timestamp, name, linkedin_url, headline, company, job_title, about, num_experiences, num_educations

### experiences.csv
One row per work experience with: timestamp, person_name, linkedin_url, position_title, institution_name, from_date, to_date, duration, location, description

### educations.csv
One row per education with: timestamp, person_name, linkedin_url, degree, institution_name, from_date, to_date, description

## Requirements

- Python 3.7+
- Selenium
- ChromeDriver
- Chrome browser

## Use Cases

- **Recruiters**: Building candidate databases
- **Market Researchers**: Analyzing professional profiles
- **Sales Teams**: Lead generation and prospecting
- **Academic Research**: Studying professional networks

## Notes

- Use responsibly and in accordance with LinkedIn's Terms of Service
- The scraper includes anti-detection features but excessive use may still result in account restrictions
- Random delays between profiles help mimic human behavior
- All data is exported immediately after each profile is scraped

## License

[Add your license here]

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

