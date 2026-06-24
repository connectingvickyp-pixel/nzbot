import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://www.immigration.govt.nz/work/requirements-for-work-visas/approved-employers/accredited-employer-list/")
        await asyncio.sleep(5)
        await page.screenshot(path="screenshot.png", full_page=True)
        await browser.close()

asyncio.run(run())
