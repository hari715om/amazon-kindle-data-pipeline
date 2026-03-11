"""
Script 2: Extract Book Details
========================================================================
Iterates through the URLs in data/raw/bestsellers.json, visits each individual
product page, extracts Description, Publisher, and Publication Date.

Output: data/raw/book_details.json
"""

import json
import os
import re
import sys
import requests
import concurrent.futures
from bs4 import BeautifulSoup

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
RAW_DIR = os.path.join(PROJECT_DIR, "data", "raw")
INPUT_FILE = os.path.join(RAW_DIR, "bestsellers.json")
OUTPUT_FILE = os.path.join(RAW_DIR, "book_details.json")

# Standard headers to bypass basic blocks
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive"
}


def extract_details_from_url(url: str) -> dict:
    result = {"url": url, "description": None, "publisher": None, "publication_date": None}
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            return result
            
        soup = BeautifulSoup(response.text, "lxml")

        # Description
        desc_div = soup.select_one("#bookDescription_feature_div") or soup.select_one("div[data-feature-name='bookDescription']")
        if desc_div:
            desc_text = desc_div.get_text(separator=" ", strip=True)
            result["description"] = re.sub(r"^(Read more|Book Description)\s*", "", desc_text).strip()

        # Publisher & Publication Date
        detail_section = soup.select_one("#detailBullets_feature_div")
        if detail_section:
            for li in detail_section.select("li span.a-list-item"):
                text = li.get_text(separator=" ", strip=True).replace("\u200e", "").replace("\u200f", "").replace("\u202a", "").replace("\u202c", "")
                if "Publisher" in text:
                    parts = text.split(":", 1)
                    if len(parts) > 1:
                        pub = parts[1].strip()
                        date_match = re.search(r"\(([^)]+)\)", pub)
                        if date_match:
                            result["publisher"] = pub[:date_match.start()].strip()
                            if not result["publication_date"]: result["publication_date"] = date_match.group(1).strip()
                        else:
                            result["publisher"] = pub
                elif "Publication date" in text.lower() or "publication date" in text.lower():
                    parts = text.split(":", 1)
                    if len(parts) > 1:
                        result["publication_date"] = parts[1].strip()

        # Fallbacks
        if not result["publisher"] or not result["publication_date"]:
            table = soup.select_one("#productDetailsTable")
            if table:
                for row in table.select("tr"):
                    h, v = row.select_one("th"), row.select_one("td")
                    if h and v:
                        h_t, v_t = h.get_text(strip=True), v.get_text(strip=True)
                        if "Publisher" in h_t and not result["publisher"]: result["publisher"] = v_t
                        if "Publication" in h_t and not result["publication_date"]: result["publication_date"] = v_t

    except Exception as e:
        pass

    return result


def main():
    print("=" * 65)
    print(" Script 2: Extract Book Details (Part 2) - Fast Concurrent")
    print("=" * 65)

    if not os.path.exists(INPUT_FILE):
        print(f"ERROR: {INPUT_FILE} not found. Run extract_bestsellers.py first.")
        sys.exit(1)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        books = json.load(f)

    # Dedpulicate URLs to process
    urls_to_fetch = [book["url"] for book in books if book.get("url")]
    print(f"Loaded {len(books)} books. Fetching details for {len(urls_to_fetch)} URLs concurrently...")
    book_details = []

    # Process concurrently using ThreadPoolExecutor for massive speedup
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        # Submit all tasks
        future_to_url = {executor.submit(extract_details_from_url, url): url for url in urls_to_fetch}
        completed = 0
        total = len(urls_to_fetch)
        
        # Gather as they finish
        for future in concurrent.futures.as_completed(future_to_url):
            url = future_to_url[future]
            try:
                details = future.result()
                book_details.append(details)
            except Exception as exc:
                print(f"  URL {url} generated an exception: {exc}")
                book_details.append({"url": url, "description": None, "publisher": None, "publication_date": None})
            
            completed += 1
            if completed % 10 == 0:
                print(f"  [{completed}/{total}] pages processed...")

    os.makedirs(RAW_DIR, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(book_details, f, indent=2, ensure_ascii=False)
    
    print(f"\nSaved raw JSON to → {OUTPUT_FILE}")
    print("Done ✓")


if __name__ == "__main__":
    main()
