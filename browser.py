from seleniumbase import sb_cdp

sb = sb_cdp.Chrome(browser_executable_path="/usr/bin/chromium", headless=True)
endpoint_url = sb.get_endpoint_url()
