"""
main.py
───────
Web Search Agent — extracts all hyperlinks from a Google search results page.

Usage:
    python3 main.py

Opens Chrome in incognito, searches Google for a keyword you provide,
and prints every hyperlink found on the results page. No API key needed.
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


def open_incognito_browser():
    options = Options()
    options.add_argument("--incognito")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument(
        "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )
    driver.maximize_window()
    return driver


def search_google(driver, keyword):
    driver.get(f"https://www.google.com/search?q={keyword}")
    time.sleep(2)

    # Accept cookie/consent dialog if it appears
    try:
        accept = driver.find_element(By.XPATH, "//button[contains(., 'Accept')]")
        accept.click()
        time.sleep(1)
    except Exception:
        pass


def extract_hyperlinks(driver):
    try:
        WebDriverWait(driver, 5).until(
            EC.presence_of_all_elements_located((By.TAG_NAME, "a"))
        )
    except Exception:
        pass

    all_anchors = driver.find_elements(By.TAG_NAME, "a")
    seen = set()
    links = []

    for anchor in all_anchors:
        try:
            href = anchor.get_attribute("href")
            text = anchor.text.strip()

            if (
                href
                and href.startswith("http")
                and href not in seen
                and "google.com/search" not in href
                and "accounts.google.com" not in href
            ):
                seen.add(href)
                links.append({"text": text or "(no text)", "url": href})
        except Exception:
            continue

    return links


def print_results(keyword, links):
    print("\n" + "═" * 70)
    print(f"  HYPERLINKS FOUND — Google search: \"{keyword}\"")
    print("═" * 70)
    print(f"  Total links found: {len(links)}\n")

    for i, link in enumerate(links, 1):
        print(f"  {i:>3}. {link['text'][:60]}")
        print(f"       {link['url']}")
        print()

    print("═" * 70)


def main():
    print("\n" + "═" * 70)
    print("  WEB SEARCH AGENT — Google Hyperlink Extractor")
    print("═" * 70)

    keyword = input("\n  Enter keyword to search: ").strip()
    if not keyword:
        print("  No keyword entered. Exiting.")
        return

    print(f"\n  [1/4] Opening Chrome in incognito mode...")
    driver = open_incognito_browser()

    try:
        print(f"  [2/4] Searching Google for: {keyword}")
        search_google(driver, keyword)

        print(f"  [3/4] Extracting hyperlinks from results page...")
        links = extract_hyperlinks(driver)

        print(f"  [4/4] Done — found {len(links)} links.")
        print_results(keyword, links)

    finally:
        driver.quit()
        print("  Browser closed.\n")


if __name__ == "__main__":
    main()
