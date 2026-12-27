from seleniumbase import cdp_driver


async def create_browser():
    browser = await cdp_driver.start_async(
        browser_executable_path="/usr/bin/chromium",
        headless=True
    )

    endpoint_url = browser.get_endpoint_url()
    return browser, endpoint_url