import asyncio
from playwright.async_api import async_playwright
from src import config
from src.helpers import log_message

class BrowserManager:
    """Manages the Playwright browser instance and context."""

    def __init__(self, headless=config.HEADLESS):
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    async def start(self):
        """Initializes the browser and page."""
        log_message(f"Starting browser (headless={self.headless})...")
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=self.headless)
        self.context = await self.browser.new_context(user_agent=config.USER_AGENT)
        self.page = await self.context.new_page()
        return self.page

    async def stop(self):
        """Closes the browser and stops Playwright."""
        log_message("Stopping browser...")
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    async def handle_popups(self):
        """Handles common website banners and popups."""
        # 1. Travel Disruption Banner
        try:
            banner_close = self.page.locator(config.BANNER_CLOSE_BTN)
            # Find all visible close buttons and click them
            count = await banner_close.count()
            for i in range(count):
                if await banner_close.nth(i).is_visible(timeout=2000):
                    await banner_close.nth(i).click()
                    log_message("Site banner closed.")
        except Exception:
            pass

        # 2. Welcome Popup
        try:
            welcome_close = self.page.locator(config.WELCOME_CLOSE_BTN)
            if await welcome_close.is_visible(timeout=3000):
                await welcome_close.click()
                log_message("Welcome popup closed.")
        except Exception:
            pass

        # 3. Cookie Banner
        try:
            cookie_btn = self.page.locator(config.COOKIE_ACCEPT_BTN)
            if await cookie_btn.is_visible(timeout=3000):
                await cookie_btn.click()
                log_message("Cookie banner accepted.")
        except Exception:
            pass

    async def navigate_to_search(self):
        """Navigates to the Accredited Employer List page."""
        await self.page.goto(config.BASE_URL, wait_until="networkidle")
        await self.handle_popups()
        # Scroll to search section
        await self.page.evaluate("window.scrollTo(0, 1000)")
