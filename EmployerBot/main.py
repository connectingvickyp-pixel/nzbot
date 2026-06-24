import asyncio
import sys
import os
from src.pdf_reader import PDFReader
from src.browser import BrowserManager
from src.scraper import Scraper
from src.excel_writer import ExcelWriter
from src.helpers import log_message
from src import config

async def main():
    # Ensure directories exist
    os.makedirs("input", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    log_message("Starting EmployerBot...")

    # 1. Read PDF
    reader = PDFReader(config.INPUT_PDF)
    companies = reader.get_companies()

    if not companies:
        log_message("No companies found in PDF or PDF missing. Exiting.", level="error")
        return

    # 2. Initialize Excel Writer (Resume Support)
    writer = ExcelWriter(config.OUTPUT_EXCEL)
    processed_companies = writer.get_processed_companies()

    # Filter out already processed
    to_process = [c for c in companies if c not in processed_companies]
    log_message(f"Total: {len(companies)} | Already processed: {len(processed_companies)} | Remaining: {len(to_process)}")

    if not to_process:
        log_message("All companies already processed.")
        return

    # 3. Start Browser
    browser_mgr = BrowserManager()
    page = await browser_mgr.start()
    scraper = Scraper(page)

    try:
        await browser_mgr.navigate_to_search()

        count = len(processed_companies)
        total = len(companies)

        for i, company in enumerate(to_process):
            count += 1
            print(f"[{count} / {total}] Processing {company}")

            result = None
            # Retry Logic
            for attempt in range(config.RETRY_COUNT):
                result = await scraper.search_company(company)
                if result is not None:
                    break
                log_message(f"Retry {attempt + 1} for {company}...")
                await asyncio.sleep(2)

            if result:
                writer.add_record(result)
                log_message(f"Success: {company}")
            else:
                # Mark as not found
                writer.add_record({
                    "Company Name": company,
                    "Found": "NO",
                    "Trading Name": "",
                    "NZBN": "",
                    "Accreditation Expiry": ""
                })
                log_message(f"Not Found: {company}")

            # Auto Save
            if count % config.AUTO_SAVE_INTERVAL == 0:
                writer.save()
                log_message(f"Auto-saved progress at {count} records.")

    except Exception as e:
        log_message(f"Critical error during execution: {str(e)}", level="error")
    finally:
        writer.save() # Final save
        await browser_mgr.stop()
        log_message("EmployerBot finished.")

if __name__ == "__main__":
    asyncio.run(main())
