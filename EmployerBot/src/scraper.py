import asyncio
import re
from src import config
from src.helpers import log_message, clean_text

class Scraper:
    """Handles the searching and data extraction logic."""

    def __init__(self, page):
        self.page = page

    def normalize(self, text):
        """Normalizes text for comparison."""
        if not text:
            return ""
        # Lowercase, remove non-alphanumeric, and strip
        text = text.lower()
        text = re.sub(r'[^a-z0-9]', ' ', text)
        return ' '.join(text.split())

    async def search_company(self, company_name):
        """Performs a search for a company name with fallback logic."""
        log_message(f"Searching for: {company_name}")

        # Attempt 1: Enter key
        await self.page.fill(config.SEARCH_INPUT, "")
        await self.page.fill(config.SEARCH_INPUT, company_name)
        await self.page.press(config.SEARCH_INPUT, "Enter")
        await asyncio.sleep(config.SEARCH_DELAY)

        # Attempt 2: Search Button if no results yet or just to be sure
        if await self.is_no_results():
            log_message("Attempting search via Search Button...")
            await self.page.click(config.SEARCH_BUTTON)
            await asyncio.sleep(config.SEARCH_DELAY)

        # Attempt 3: Re-enter and Search if still no results
        if await self.is_no_results():
            log_message("Re-entering search term and clicking Search Button...")
            await self.page.fill(config.SEARCH_INPUT, "")
            await self.page.fill(config.SEARCH_INPUT, company_name)
            await self.page.click(config.SEARCH_BUTTON)
            await asyncio.sleep(config.SEARCH_DELAY)

        if await self.is_no_results():
            log_message(f"No results found for {company_name}")
            return None

        # Try to find matching result link
        try:
            # Get all result card titles/links
            # We look for links within the results container
            links = self.page.locator(f"{config.RESULTS_CONTAINER} a")
            count = await links.count()

            normalized_search = self.normalize(company_name)

            for i in range(count):
                link_text = await links.nth(i).inner_text()
                if normalized_search in self.normalize(link_text):
                    log_message(f"Found matching result: {link_text}")
                    await links.nth(i).click()
                    await asyncio.sleep(1) # Wait for expansion
                    return await self.extract_data(company_name)

            # If no normalized match found in links, try clicking the first result if it exists
            if count > 0:
                log_message("No exact normalized match, clicking first result as fallback...")
                await links.nth(0).click()
                await asyncio.sleep(1)
                return await self.extract_data(company_name)

        except Exception as e:
            log_message(f"Error finding matching result for {company_name}: {str(e)}", level="error")

        return None

    async def is_no_results(self):
        """Checks multiple signals to determine if no results were found."""
        try:
            # 1. Check for 'no results' text
            content = await self.page.inner_text("body")
            if config.NO_RESULTS_TEXT in content:
                return True

            # 2. Check result card count
            cards = self.page.locator(config.RESULT_CARD)
            if await cards.count() == 0:
                # Double check if results container even has anything
                container_html = await self.page.inner_html(config.RESULTS_CONTAINER)
                if not container_html.strip():
                    return True

            # 3. Check for company link detection (redundant but safe)
            links = self.page.locator(f"{config.RESULTS_CONTAINER} a")
            if await links.count() == 0:
                return True

            return False
        except Exception:
            return True # Assume no results on error during check

    async def extract_data(self, company_name):
        """Extracts company details from the expanded result card."""
        try:
            data = await self.page.evaluate("""(labels) => {
                const results = {};
                const divs = Array.from(document.querySelectorAll('div, span, dt, dd, p, b, strong, li'));

                for (const [key, label] of Object.entries(labels)) {
                    // Find the element that exactly matches the label
                    const labelEl = divs.find(el => {
                        const t = el.innerText ? el.innerText.trim() : "";
                        return t === label;
                    });

                    if (labelEl) {
                        let val = "";
                        // Case 1: Value is in next sibling
                        if (labelEl.nextElementSibling) {
                            val = labelEl.nextElementSibling.innerText.trim();
                        }
                        // Case 2: Value is in parent's second child
                        if (!val && labelEl.parentElement && labelEl.parentElement.children.length > 1) {
                             const siblings = Array.from(labelEl.parentElement.children);
                             const idx = siblings.indexOf(labelEl);
                             if (idx !== -1 && siblings[idx+1]) {
                                 val = siblings[idx+1].innerText.trim();
                             }
                        }
                        results[key] = val;
                    } else {
                        results[key] = "";
                    }
                }
                return results;
            }""", config.LABELS)

            return {
                "Company Name": company_name,
                "Found": "YES",
                "Trading Name": data.get("trading_name", ""),
                "NZBN": data.get("nzbn", ""),
                "Accreditation Expiry": data.get("expiry", "")
            }
        except Exception as e:
            log_message(f"Extraction error for {company_name}: {str(e)}", level="error")
            return None
