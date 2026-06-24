import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://www.immigration.govt.nz/work/requirements-for-work-visas/approved-employers/accredited-employer-list/")
        await asyncio.sleep(2)

        # Try to search for a known company to see results
        # "Microsoft" might be there? Or "Google"?
        await page.fill("#search-filter-input-keyword", "Microsoft")
        await page.press("#search-filter-input-keyword", "Enter")
        await asyncio.sleep(5)

        await page.screenshot(path="results_screenshot.png", full_page=True)

        content = await page.content()
        with open("page_content.html", "w") as f:
            f.write(content)

        await browser.close()

asyncio.run(run())
