# Dynamic University Course Scraper

A robust, fully dynamic web scraper built with Playwright meant to discover academic course sections on any university website and extract granular course details (fees, eligibility, duration, and discipline) without hardcoded URLs.

## Features

- **Dynamic Discovery**: Automatically scans homepages for keywords (e.g., "Courses", "Admissions", "Undergraduate") to find course listing pages.
- **Deep Scraping**: Navigates from listing pages to individual course detail pages to capture specific metadata.
- **Intelligent Classification**:
    - **Fees**: Captures currency (INR, USD, GBP, etc.) and proximity to tuition keywords.
    - **Duration**: Extracts program length (e.g., "3 years", "one year") from text snippets.
    - **Eligibility**: Captures real entry requirements and admission criteria.
    - **Discipline**: Automatically classifies courses into fields like Engineering, Science, Arts, Business, etc.
- **Localized Support**: Enhanced heuristics for Indian, UK, and US universities (including `.ac.in`, `.edu`, and `.ac.uk`).
- **Data Export**: Cleans and exports all extracted data into a structured Excel format (`data/output.xlsx`).

## Project Structure

```text
├── main.py             # Entry point (orchestrates scraping, cleaning, and export)
├── src/
│   ├── scraper.py      # Core scraping engine & section discovery logic
│   ├── cleaner.py      # Data cleaning & normalization logic
│   ├── exporter.py     # Excel export logic using Pandas/Openpyxl
│   └── utils.py        # Utility helper functions
├── data/
│   └── output.xlsx     # Final extracted dataset
└── README.md           # Project documentation
```

## Prerequisites

- **Python 3.x**
- **Playwright**: Handles dynamic JavaScript rendering.
- **Pandas/Openpyxl**: Required for data export.

## Installation

1. Install required Python packages:
   ```bash
   pip install playwright pandas openpyxl
   ```

2. Install Playwright browser drivers:
   ```bash
   python -m playwright install chromium
   ```

## Usage

1. Open `src/scraper.py` and modify the `UNIVERSITY_URLS` list to include the target institutions.
2. Run the main script:
   ```bash
   python main.py
   ```
3. Monitor the progress in the console. The final data will be exported to `data/output.xlsx`.

## Technology Stack

- **Core**: Python
- **Dynamic Scraping**: Playwright
- **Parsing**: LXML
- **Data Processing**: Pandas
- **Export**: Openpyxl
