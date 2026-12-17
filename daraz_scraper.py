from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.keys import Keys
import csv
import time
import random
import pandas as pd
import argparse
import os
from urllib.parse import quote_plus

class Selenium_Helper:

    @staticmethod
    def get_element(driver, by, element, parent=None, timeout=15, elements=False):
        target = parent if parent is not None else driver
        try:
            WebDriverWait(target, timeout).until(
                EC.presence_of_element_located((by, element))
            )

            if elements:
                return target.find_elements(by, element)

            return target.find_element(by, element)

        except TimeoutException:
            return None

    @staticmethod
    def scroll_to_bottom(driver, step=1000, pause_time=0.35):
        last_height = driver.execute_script("return document.body.scrollHeight")
        current_position = 0

        while current_position < last_height:
            current_position += step
            driver.execute_script(f"window.scrollTo(0, {current_position});")
            time.sleep(pause_time)

            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height > last_height:
                last_height = new_height

    @classmethod
    def search_source(cls, driver, keywords, scroll_bottom=False):
        search_bar = cls.get_element(driver, By.ID, "q")
        if not search_bar:
            return False

        try:
            search_bar.clear()
            search_bar.send_keys(keywords)
            time.sleep(0.5) 
            search_bar.send_keys(Keys.ENTER)
            
            if "catalog" not in driver.current_url:
                submit_search = cls.get_element(driver, By.CLASS_NAME, "search-box__button--1oH7", timeout=5)
                if submit_search:
                    submit_search.click()

            if scroll_bottom:
                cls.scroll_to_bottom(driver)
            return True
        except Exception as e:
            print(f"[ERROR] Search Failed: {e}")
            return False

def scraper(driver):
    initial_check = Selenium_Helper.get_element(
        driver,
        By.CSS_SELECTOR,
        'div[data-qa-locator="product-item"], .Bm3ON',
        timeout=15
    )
    if not initial_check:
        print("[WARN] Product grid did not load on this page.")
        return []

    Selenium_Helper.scroll_to_bottom(driver)

    products = Selenium_Helper.get_element(
        driver,
        By.CSS_SELECTOR,
        'div[data-qa-locator="product-item"], .Bm3ON',
        elements=True
    )

    if not products:
        print("[WARN] No product cards found on this page.")
        return []

    scraped_data = []

    for product in products:
        product_data = {
            "name": "N/A",
            "price": "N/A",
            "img": "N/A",
            "url": "N/A",
            "area": "N/A",
            "sold": "N/A",
            "rating": "N/A"
        }

        try:
            imgs = Selenium_Helper.get_element(driver, By.CSS_SELECTOR, ".picture-wrapper img, img", parent=product, timeout=0, elements=True) or []
            for img_el in imgs:
                src = (
                    img_el.get_attribute("src")
                    or img_el.get_attribute("data-src")
                    or img_el.get_attribute("data-ks-lazyload")
                    or ""
                )

                if not src or src.startswith("data:image"):
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", img_el)
                    time.sleep(0.4)
                    src = (
                        img_el.get_attribute("src")
                        or img_el.get_attribute("data-src")
                        or img_el.get_attribute("data-ks-lazyload")
                        or ""
                    )

                if src and not src.startswith("data:image") and ("lazcdn" in src or "alicdn" in src or src.startswith("http")):
                    product_data["img"] = src
                    break
        except Exception:
            pass

        try:
            link_el = Selenium_Helper.get_element(driver, By.TAG_NAME, "a", parent=product, timeout=0)
            if link_el and link_el.get_attribute("href"):
                product_data["url"] = link_el.get_attribute("href")
        except Exception:
            pass

        try:
            name_container = Selenium_Helper.get_element(driver, By.CLASS_NAME, "RfADt", parent=product, timeout=0)
            if name_container:
                link_tag = Selenium_Helper.get_element(driver, By.TAG_NAME, "a", parent=name_container, timeout=0)
                if link_tag and link_tag.get_attribute("title"):
                    product_data["name"] = link_tag.get_attribute("title").strip()
        except Exception:
            pass

        try:
            price_el = Selenium_Helper.get_element(driver, By.CLASS_NAME, "ooOxS", parent=product, timeout=0)
            if price_el and price_el.text:
                product_data["price"] = price_el.text.strip()
        except Exception:
            pass

        try:
            area_el = Selenium_Helper.get_element(driver, By.CLASS_NAME, "oa6ri", parent=product, timeout=0)
            if area_el and area_el.text:
                product_data["area"] = area_el.text.strip()
        except Exception:
            pass

        try:
            sold_el = Selenium_Helper.get_element(driver, By.CLASS_NAME, "_1cEkb", parent=product, timeout=0, elements=True)
            if sold_el and sold_el[0].text:
                product_data["sold"] = sold_el[0].text.strip()
        except Exception:
            pass

        try:
            rating_div = Selenium_Helper.get_element(driver, By.CSS_SELECTOR, "div.mdmmT._32vUv", parent=product, timeout=0, elements=True)
            if rating_div:
                stars = rating_div[0].find_elements(By.CSS_SELECTOR, "i._9-ogB.Dy1nx")
                product_data["rating"] = f"{len(stars)} / 5"
        except Exception:
            pass

        scraped_data.append(product_data)

    return scraped_data



def main_scraper(query, num_of_pages=1, headless=False, user_profile=False):

    options = Options()
    options.page_load_strategy = "eager"
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--window-size=1920,1080")
    if headless:
        options.add_argument("--headless=new")
    if user_profile:
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        profile_dir = os.path.join(BASE_DIR, "chrome_profile")
        options.add_argument(f"--user-data-dir={profile_dir}")

    driver = webdriver.Chrome(options=options)
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    })
    print("[INFO] Browser launched successfully!")

    total_scraped_data = []

    try:
        encoded_query = quote_plus(query)
        driver.get(f"https://www.daraz.pk/catalog/?q={encoded_query}")
        total_products = Selenium_Helper.get_element(driver, By.CSS_SELECTOR, "div.M4pDu")
        if total_products:
            print(f"[INFO] {total_products.text}")

        pages = Selenium_Helper.get_element(driver, By.CSS_SELECTOR, "li.ant-pagination-item a", elements=True)
        total_pages = int(pages[-1].text) if pages else 1
        pages_to_scrape = min(num_of_pages, total_pages)

        print(f"[INFO] Scraping {pages_to_scrape} of {total_pages} available pages for '{query}'...\n")

        for i in range(1, pages_to_scrape + 1):
            if i > 1:
                delay = random.uniform(2.0, 4.5)
                print(f"    [WAIT] Pausing {delay:.1f}s before next page...")
                time.sleep(delay)
                driver.get(f"https://www.daraz.pk/catalog/?page={i}&q={encoded_query}")

            page_items = scraper(driver)
            total_scraped_data.extend(page_items)
            print(f"    [PAGE {i}/{pages_to_scrape}] Scraped {len(page_items)} products.")

    except Exception as e:
        print(f"[ERROR] Scraper interrupted: {e}")

    finally:
        driver.quit()
        print("[INFO] Browser closed.")

    return total_scraped_data

def saver(scraped_data, save_as="csv", filename="daraz_products"):
	if not scraped_data:
		print("[WARN] No data found to save!")
		return

	if save_as == "xlsx":
		df = pd.DataFrame(scraped_data)
		df.to_excel(f"{filename}.xlsx", index=False, sheet_name="Products")
		print(f"[DONE] Successfully saved {len(scraped_data)} products to {filename}.xlsx!")
		return

	fieldnames = ["name", "price", "rating", "sold", "area", "url", "img"]
	with open(f"{filename}.csv", "w", newline="", encoding="utf-8-sig") as f:
		writer = csv.DictWriter(f, fieldnames=fieldnames)
		writer.writeheader()
		writer.writerows(scraped_data)

	print(f"[DONE] Successfully saved {len(scraped_data)} products to {filename}.csv!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape product listings from Daraz.pk.")
    parser.add_argument("-q", "--query", required=True, help="Search keyword (e.g., 'wireless earbuds')")
    parser.add_argument("-p", "--pages", type=int, default=1, help="Number of result pages to scrape")
    parser.add_argument("-f", "--format", choices=["csv", "xlsx"], default="csv", help="Output file format (csv or xlsx)")
    parser.add_argument("-n", "--name", default="daraz_products", help="Output filename without extension")
    parser.add_argument("--headless", action="store_true", help="Run Chrome in headless mode")
    parser.add_argument("--profile", action="store_true", help="Persist Chrome session cookies across runs")

    args = parser.parse_args()

    data = main_scraper(query=args.query, num_of_pages=args.pages, headless=args.headless, user_profile=args.profile)
    saver(data, save_as=args.format, filename=args.name)