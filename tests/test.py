from playwright.async_api import async_playwright
import asyncio
async def parse_some_url(url: str, selector: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(2000)

        html = await page.locator(selector).first.inner_text()

        await browser.close()

        return html

result = asyncio.run(parse_some_url("https://github.com/microsoft/playwright/commits/main/", "li.timelineRowItem__iYNljQ.top__v96IuA:first-child h4.heading__fzQskI a"))
print(result)

