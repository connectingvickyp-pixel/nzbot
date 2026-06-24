import asyncio
from src import config
from src.helpers import log_message, clean_text

class Scraper:
    """Handles the searching and data extraction logic."""

    def __init__(self, page):
        self.page = page

    async def search_company(self, company_name):
        """Performs a search for a company name."""
        log_message(f"Searching for: {company_name}")

        # Clear search and fill
        await self.page.fill(config.SEARCH_INPUT, "")
        await self.page.fill(config.SEARCH_INPUT, company_name)
        await self.page.press(config.SEARCH_INPUT, "Enter")

        # Wait for results or 'no results' message
        try:
            # We wait for either the results to show up or the no results text
            await asyncio.sleep(config.SEARCH_DELAY)

            # Check for "Displaying 0 - 0 of 0 results"
            # It's better to look for the results container text
            results_text = await self.page.inner_text("body")
            if config.NO_RESULTS_TEXT in results_text:
                log_message(f"No results found for {company_name}")
                return None

            # Try to find a link that contains the company name
            # Sometimes the exact name isn't a single element text,
            # so we look for any element in the results list.

            # The structure from v10 was that the name is a clickable element
            # Let's try to click the first element in the results that isn't a header
            # Based on the screenshot, clicking the company name works.

            # Search specifically for the company name in the results container
            result_selector = f"text={company_name}"
            try:
                # Wait for the text to appear
                await self.page.wait_for_selector(result_selector, timeout=5000)
                await self.page.click(result_selector)
                await asyncio.sleep(1) # Wait for expansion
                return await self.extract_data(company_name)
            except Exception:
                # Fallback: if exact text click fails, maybe try first matching result
                log_message(f"Company {company_name} link not visible in results, trying first matching result...")
                # There's usually a results list. Let's look for any result item.
                # In the screenshot, it's a div with company name.
                pass

            return None

        except Exception as e:
            log_message(f"Error searching {company_name}: {str(e)}", level="error")
            return None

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
