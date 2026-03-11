"""
Script 1: Extract Bestsellers
========================================================================
Extracts basic metadata from the Amazon Kindle Best Sellers page
for the Paranormal Romance category (Top 100 books).

Uses Playwright to handle Amazon's lazy-loaded content (scroll-triggered).
Saves output to: data/raw/bestsellers.json
"""

import json
import os
import re
import sys
import time

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

BASE_URL = "https://www.amazon.com/Best-Sellers-Kindle-Store-Paranormal-Romance/zgbs/digital-text/158566011"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
RAW_DIR = os.path.join(PROJECT_DIR, "data", "raw")


def make_absolute_url(href: str) -> str | None:
    if href is None: return None
    return href if href.startswith("http") else "https://www.amazon.com" + href


def fetch_full_page_html(page, url: str) -> str:
    print(f"  Navigating to: {url}")
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2000)

    prev_count = 0
    for _ in range(15):
        page.evaluate("window.scrollBy(0, 800)")
        page.wait_for_timeout(500)
        count = page.evaluate("document.querySelectorAll('div#gridItemRoot').length")
        if count >= 50: break
        if count > prev_count: prev_count = count

    page.wait_for_timeout(1000)
    final_count = page.evaluate("document.querySelectorAll('div#gridItemRoot').length")
    print(f"  Items found on page after scrolling: {final_count}")
    return page.content()


def extract_books_from_html(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    books = []
    items = soup.select("div#gridItemRoot")

    for item in items:
        # Rank (Raw Text)
        rank_el = item.select_one("span.zg-bdg-text")
        rank_raw = rank_el.get_text(strip=True) if rank_el else None

        # Title & URL
        title_link = item.select_one("a.a-link-normal[role='link']")
        if not title_link: title_link = item.select_one("a.a-link-normal[href*='/dp/']")

        title_raw = None
        url = None
        if title_link:
            title_div = title_link.select_one("div[class*='p13n-sc-css-line-clamp']")
            title_raw = title_div.get_text(strip=True) if title_div else title_link.get_text(strip=True)
            url = make_absolute_url(title_link.get("href"))

        # Author
        author_raw = None
        author_el = item.select_one("a.a-link-child")
        if author_el:
            author_raw = author_el.get_text(strip=True)
        else:
            author_row = item.select_one("div.a-row.a-size-small")
            if author_row:
                author_span = author_row.select_one("span.a-color-base")
                if author_span: author_raw = author_span.get_text(strip=True)

        # Rating & Reviews
        rating_raw = None
        reviews_raw = None
        rating_link = item.select_one("a[href*='/product-reviews/']")
        if rating_link:
            aria = rating_link.get("aria-label", "")
            rating_raw = aria
            review_span = rating_link.select_one("span.a-size-small")
            reviews_raw = review_span.get_text(strip=True) if review_span else aria
        else:
            star_icon = item.select_one("span.a-icon-alt")
            if star_icon: rating_raw = star_icon.get_text(strip=True)

        # Price
        price_raw = None
        price_el = item.select_one("span.p13n-sc-price") or item.select_one("span._cDEzb_p13n-sc-price_3mJ9Z") or item.select_one("span.a-color-price")
        if price_el: price_raw = price_el.get_text(strip=True)

        books.append({
            "rank": rank_raw,
            "title": title_raw,
            "author": author_raw,
            "rating": rating_raw,
            "reviews": reviews_raw,
            "price": price_raw,
            "url": url,
        })
    return books


def main():
    print("=" * 65)
    print(" Script 1: Extract Bestsellers (Part 1)")
    print("=" * 65)

    all_books = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            locale="en-US"
        )
        page = context.new_page()

        print("Fetching bestseller page 1 …")
        html1 = fetch_full_page_html(page, BASE_URL)
        page1_books = extract_books_from_html(html1)
        all_books.extend(page1_books)
        print(f"  Books extracted from page 1: {len(page1_books)}")

        soup1 = BeautifulSoup(html1, "lxml")
        next_link = soup1.select_one("ul.a-pagination li.a-last a")
        if next_link and next_link.get("href"):
            page2_url = make_absolute_url(next_link["href"])
            time.sleep(1)
            print("Fetching bestseller page 2 …")
            html2 = fetch_full_page_html(page, page2_url)
            page2_books = extract_books_from_html(html2)
            all_books.extend(page2_books)
            print(f"  Books extracted from page 2: {len(page2_books)}")

        browser.close()

    if not all_books:
        print("ERROR: No books were extracted.")
        sys.exit(1)

    os.makedirs(RAW_DIR, exist_ok=True)
    json_path = os.path.join(RAW_DIR, "bestsellers.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_books, f, indent=2, ensure_ascii=False)
    
    print(f"\nTotal books extracted: {len(all_books)}")
    print(f"Saved raw JSON to → {json_path}")
    print("Done ✓")


if __name__ == "__main__":
    main()
