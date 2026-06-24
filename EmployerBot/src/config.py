# Configuration settings for the EmployerBot

# Website URL
BASE_URL = "https://www.immigration.govt.nz/work/requirements-for-work-visas/approved-employers/accredited-employer-list/"

# Browser settings
HEADLESS = True  # Production ready
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"

# Selectors
SEARCH_INPUT = "#search-filter-input-keyword"
COOKIE_ACCEPT_BTN = "button:has-text('Accept all')"
BANNER_CLOSE_BTN = "button.site-banner-close"
RESULTS_CONTAINER = ".search-filter-results"
NO_RESULTS_TEXT = "Displaying 0 - 0 of 0 results"
RESULTS_COUNT_TEXT = "Displaying 1 - 1 of 1 results" # Example pattern

# Search & Scrape Settings
SEARCH_DELAY = 2  # Seconds to wait after search
RETRY_COUNT = 3   # Number of retries for failed companies
AUTO_SAVE_INTERVAL = 10  # Save Excel every 10 records

# Excel Columns
COLUMNS = ["Company Name", "Found", "Trading Name", "NZBN", "Accreditation Expiry"]

# Data Labels for extraction
LABELS = {
    "trading_name": "Trading Name",
    "nzbn": "NZBN",
    "expiry": "Expiry Date of Accreditation"
}

# Paths
INPUT_PDF = "input/companies.pdf"
OUTPUT_EXCEL = "output/results.xlsx"
LOG_FILE = "logs/bot.log"
