# EmployerBot: Immigration NZ Accredited Employer Search

Automated tool to check company accreditation status on the Immigration New Zealand website.

## Setup

1.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Install Playwright browsers:**
    ```bash
    playwright install chromium
    ```

3.  **Input Data:**
    Place your PDF file containing company names at `input/companies.pdf`.

## Usage

Run the bot:
```bash
python main.py
```

## Features
- **PDF Extraction:** Extracts company names automatically using `pdfplumber`.
- **Playwright Automation:** Handles cookies, banners, and dynamic search.
- **Resume Support:** If the bot stops, it will continue from the last unprocessed company.
- **Auto-Save:** Saves results to `output/results.xlsx` every 10 records.
- **Logging:** Detailed logs available in `logs/bot.log`.
- **Robust Extraction:** Uses sophisticated DOM traversal to find data labels and values.

## Configuration
Edit `src/config.py` to change:
- `HEADLESS`: Set to `False` to see the browser in action.
- `SEARCH_DELAY`: Adjust if the website is slow.
- `RETRY_COUNT`: Number of times to retry a failed search.
- `AUTO_SAVE_INTERVAL`: How often to save progress.

## Project Structure
- `main.py`: Entry point.
- `src/pdf_reader.py`: Logic for reading and cleaning PDF data.
- `src/browser.py`: Playwright browser management.
- `src/scraper.py`: Search and extraction logic.
- `src/excel_writer.py`: Excel file handling and resume support.
- `src/helpers.py`: Utility functions.
- `src/config.py`: Centralized configuration.
