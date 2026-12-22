from playwright.async_api import async_playwright
import asyncio
async def parse_some_url(url: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(5500)

        html = await page.locator("body").inner_text()

        await browser.close()

        return html

result = asyncio.run(parse_some_url("urlsome"))
print(result)