import time
import random
import json
import pathlib
from datetime import datetime
from playwright.sync_api import sync_playwright

# Load config relative to this file so it works from any working directory
CONFIG_PATH = pathlib.Path(__file__).parent / "config.json"
with open(CONFIG_PATH) as f:
    CONFIG = json.load(f)

# All failed profile URLs are appended to this log file for review
LOG_PATH = pathlib.Path(__file__).parent / "failed_profiles.log"


def scrape():
    raw_startups = []
    seen_urls = set()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent=CONFIG['user_agent'])
        page = context.new_page()

        # ── Phase 1: Listing pages ───────────────────────────────────────────
        for page_num in range(CONFIG['target_pages']):
            url = CONFIG['search_url_template'].format(page_num)
            print(f"Scraping page {page_num + 1}/{CONFIG['target_pages']}...")

            # Retry loop with exponential backoff (up to 3 attempts)
            loaded = False
            for attempt in range(3):
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=60000)
                    page.wait_for_selector(CONFIG['selectors']['listing_card'], timeout=15000)
                    loaded = True
                    break
                except Exception as e:
                    if attempt < 2:
                        wait = 2 ** attempt  # 1s then 2s
                        print(f"  Retry {attempt + 2}/3 after {wait}s... ({e})")
                        time.sleep(wait)
                    else:
                        print(f"  Giving up on page {page_num + 1} after 3 attempts: {e}")

            if not loaded:
                delay = random.uniform(CONFIG['delays']['min'], CONFIG['delays']['max'])
                time.sleep(delay)
                continue

            cards = page.locator(CONFIG['selectors']['listing_card']).all()
            print(f"Found {len(cards)} startups on this page.")

            for card in cards:
                startup_data = {
                    "startup_name": "N/A",
                    "description": "N/A",
                    "industry": "N/A",
                    "sector": "N/A",
                    "funding_stage": "N/A",
                    "city": "N/A",
                    "state": "N/A",
                    "dpiit_recognized": "No",
                    "active_years": "N/A",
                    "joined_date": "N/A",
                    "website": "N/A",
                    "profile_link": "N/A",
                    "source_page": url,
                    "scraped_at": datetime.now().isoformat()
                }

                try: startup_data["startup_name"] = card.locator(CONFIG['selectors']['startup_name']).inner_text(timeout=1000).strip()
                except Exception: pass
                try: startup_data["funding_stage"] = card.locator(CONFIG['selectors']['stage']).inner_text(timeout=1000).strip()
                except Exception: pass
                try: startup_data["city"] = card.locator(CONFIG['selectors']['city']).inner_text(timeout=1000).strip()
                except Exception: pass
                try: startup_data["state"] = card.locator(CONFIG['selectors']['state']).inner_text(timeout=1000).strip()
                except Exception: pass
                try: startup_data["industry"] = card.locator(CONFIG['selectors']['industry']).inner_text(timeout=1000).strip()
                except Exception: pass

                try:
                    href = card.get_attribute("href", timeout=1000)
                    if href:
                        startup_data["profile_link"] = href if href.startswith("http") else CONFIG['base_domain'] + href
                except Exception: pass

                if startup_data["profile_link"] == "N/A" or startup_data["profile_link"] in seen_urls:
                    continue
                seen_urls.add(startup_data["profile_link"])

                raw_startups.append(startup_data)

            delay = random.uniform(CONFIG['delays']['min'], CONFIG['delays']['max'])
            print(f"Waiting {delay:.2f} seconds to avoid detection...")
            time.sleep(delay)

        # ── Phase 2: Detail/profile pages ────────────────────────────────────
        print(f"Phase 2: Visiting {len(raw_startups)} profile pages for detailed extraction...")
        for idx, startup in enumerate(raw_startups):
            if startup["profile_link"] == "N/A":
                continue

            print(f"[{idx+1}/{len(raw_startups)}] Scraping profile: {startup['profile_link']}")
            try:
                page.goto(startup["profile_link"], wait_until="domcontentloaded", timeout=30000)

                try:
                    page.wait_for_selector(".bottom-content.startup-grid, div.read.margin-t20, .dpiit-recog", timeout=5000)
                except Exception: pass

                try:
                    if page.locator(".dpiit-recog").count() > 0 or page.locator("li.dpiit-recog").is_visible():
                        startup["dpiit_recognized"] = "Yes"
                    else:
                        page.wait_for_timeout(1500)
                        if page.locator(".dpiit-recog").count() > 0:
                            startup["dpiit_recognized"] = "Yes"
                except Exception: pass

                try: startup["description"] = page.locator("div.read.margin-t20").first.inner_text(timeout=2000).strip()
                except Exception: pass

                try:
                    href = page.locator("a.website").first.get_attribute("href", timeout=2000)
                    if href:
                        startup["website"] = href
                except Exception: pass

                # Primary active_years selector with fallback chain
                try: startup["active_years"] = page.locator("p.numberofyears").first.inner_text(timeout=2000).strip()
                except Exception: pass
                if startup["active_years"] in ("N/A", ""):
                    for sel in ["span.numberofyears", ".active-years p", ".startup-age", "[class*='numberofyear']"]:
                        try:
                            val = page.locator(sel).first.inner_text(timeout=1000).strip()
                            if val:
                                startup["active_years"] = val
                                break
                        except Exception:
                            pass

                try: startup["funding_stage"] = page.locator("span.title:has-text('STAGE') + span.content").first.inner_text(timeout=2000).strip()
                except Exception: pass
                try: startup["industry"] = page.locator("span.title:has-text('FOCUS INDUSTRY') + span.content").first.inner_text(timeout=2000).strip()
                except Exception: pass
                try: startup["sector"] = page.locator("span.title:has-text('FOCUS SECTOR') + span.content").first.inner_text(timeout=2000).strip()
                except Exception: pass

                try:
                    date_element = page.wait_for_selector(".active-since strong", timeout=4000)
                    if date_element:
                        startup["joined_date"] = date_element.inner_text().strip()
                except Exception:
                    try:
                        alt_element = page.wait_for_selector("text=Joined Startup India:", timeout=4000)
                        if alt_element:
                            raw_text = alt_element.inner_text().strip()
                            startup["joined_date"] = raw_text.replace("Joined Startup India: ", "").strip()
                    except Exception: pass

            except Exception as e:
                print(f"  Failed: {startup['profile_link']} — {e}")
                with open(LOG_PATH, "a", encoding="utf-8") as log:
                    log.write(f"{datetime.now().isoformat()} | FAILED | {startup['profile_link']} | {e}\n")

            time.sleep(random.uniform(0.5, 1.5))

        browser.close()
    return raw_startups