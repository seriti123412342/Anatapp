from playwright.async_api import async_playwright
import asyncio
async def parse_some_url(url: str, selector: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(2000)

        html = await page.locator(selector).first.inner_text()
        count = await html.count()
        print("Найдено элементов:", count)

        if count == 0:
            print("Элемент не найден. Проверяй CSS-селектор.")
        await browser.close()

        return html

result = asyncio.run(parse_some_url("https://www.binance.com/ru/convert/USDT/NVDAB", "div.price-box > div.bn-flex.typography-subtitle4"))
print(result)
