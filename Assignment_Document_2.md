# Document 2: Process, Prompts, and Observations

---

## SECTION 1: PROCESS / APPROACH NOTE

### 1. Tools Used
To architect and construct this data extraction pipeline, the following technology stack was selected:
*   **Python (3.12)**: Chosen for its mature, robust ecosystem of data extraction and manipulation libraries.
*   **Playwright**: Selected over traditional HTTP clients (like `requests`) because Amazon aggressively lazy-loads books 31-50 on its bestseller pages using JavaScript scroll-event listeners. Playwright provides a headless Chromium browser capable of executing JavaScript and programmatically scrolling the viewport to capture all 100 items.
*   **BeautifulSoup & lxml**: Chosen for fast, reliable parsing of the fully-rendered HTML DOM returned by Playwright.
*   **Requests & Concurrent Futures**: Utilized in the secondary extraction stage to rapidly fetch 100 individual product pages concurrently, ensuring the pipeline runs in seconds rather than minutes.
*   **Pandas**: Utilized to structure the extracted list of dictionaries into a clean DataFrame, handle missing values (`NaN`), cast data types, and export the final CSV.
*   **AI Tools (Claude 3.5 Sonnet)**: Used iteratively to generate boilerplate extraction code, identify robust CSS selectors, write precise Regex for data cleaning, and quickly troubleshoot lazy-loading edge cases via automated DOM inspection.

### 2. Workflow Overview
The pipeline executes the following step-by-step workflow:
*   **Step 1:** The primary script (`extract_bestsellers.py`) uses Playwright to access the Amazon Kindle bestseller page for the Paranormal Romance category.
*   **Step 2:** The script programmatically scrolls the page to trigger DOM lazy-loading. It extracts structured metadata (Rank, Title, Author, Rating, Review count, Price, and URL) for all 50 books on Page 1, then navigates to and repeats the process for Page 2.
*   **Step 3:** This initial data is stored in a structured intermediate JSON dataset (`data/raw/bestsellers.json`).
*   **Step 4:** The secondary script (`extract_book_details.py`) reads the intermediate dataset and iterates through the URLs. It spins up a concurrent thread pool to asynchronously visit each individual product page.
*   **Step 5:** From each product page, additional metadata involves extracting the Description, Publisher, and Publication Date using prioritized CSS selector fallbacks.
*   **Step 6:** A final processing script (`clean_dataset.py`) merges the outputs and cleans the data via Python string manipulation and Regex. 
    *   Converts rating strings (e.g., "4.6 out of 5 stars") to numeric floats (`4.6`).
    *   Strips commas and text from review counts, casting to nullable integers (`2,345` → `2345`).
    *   Strips currency symbols from prices and converts to float (`$4.99` → `4.99`).
    *   Standardizes varying publication dates into a strict `YYYY-MM-DD` string format using Python's `datetime` parser.
*   **Step 7:** The cleaned data is loaded into a Pandas DataFrame, and is finally exported into the required `romantasy_books_dataset.csv` file.

### 3. Challenges / Edge Cases
Several realistic structural abnormalities were encountered and resolved during extraction:
*   **Lazy Loading & Incomplete Data:** The `requests` library initially only returned 30 books per page. I mitigated this by transitioning to Playwright and implementing a `window.scrollBy` loop to force all 50 items into the DOM prior to extraction.
*   **Missing Ratings & Reviews (Pre-Orders):** Highly anticipated upcoming releases routinely appear on bestseller lists but feature no ratings or reviews. The script handles this organically by implementing conditional extraction logic, explicitly storing `None` (which Pandas casts as `<NA>`) when those spans are inherently missing from the HTML tree.
*   **Inconsistent HTML Structure on Product Pages:** Publisher and publication dates were not consistently located in the same DOM nodes across all books. I implemented layered extraction fallbacks, initially checking the `#detailBullets_feature_div` unordered list, then falling back to `#productDetailsTable`, applying Regex to cleanly extract dates when they were merged inside the publisher string (e.g., "Publisher (March 3, 2026)").
*   **Geolocation Pricing Variance:** Depending on the execution server's physical region, Amazon serves localized currencies (e.g., yielding INR `₹` instead of USD `$`). The pricing Regex strictly isolates the numeric value and decimal, safely yielding pure floats regardless of localized currency symbols.

### 4. How the Workflow Could Scale
To scale this script from a single local execution into an enterprise-grade data pipeline:
*   **Parameterize and Automate Page Traversal:** The script's base variable could be updated to accept an array of category URLs (or logically scrape the category tree itself) to systematically iterate through every major Kindle bestseller list across Amazon.
*   **Distributed Async Execution:** At enterprise scale, the workflow should be decoupled. A fleet of containerized workers using Docker deployed on a cloud platform (like AWS ECS) could continuously consume product URLs from a priority message queue (AWS SQS or RabbitMQ), utilizing `async_playwright` or standard `aiohttp` to parse thousands of endpoints concurrently.
*   **Proxy Rotation & Anti-Bot Evasion:** Amazon aggressively throttles high-volume automated requests. Sustained scaling requires integration with a premium rotating residential proxy pool and browser fingerprint evasion tools (like Undetected-Chromedriver or Puppeteer-Stealth plugin) to prevent sustained 503 errors and captchas.
*   **Modern Data Storage Solutions:** Instead of yielding flat CSV exports, the pipeline should ingest the cleaned dict structures directly into a relational database (e.g., PostgreSQL) or an object-storage data lake (AWS S3) built to warehouse sequential time-series data to track historical rank volatility over time.
*   **Automated Scheduling:** The pipeline could be orchestrated via Apache Airflow or AWS EventBridge (Serverless) to run as a scheduled daily cron job, populating fresh analytics dashboards.

---

## SECTION 2: AI PROMPT LOG

AI tools were utilized iteratively to accelerate boilerplate generation, troubleshoot dynamic DOM behaviors, and write sophisticated regex logic for data sanitization.

*   **Prompt 1:** "Write a Python script to scrape rank, title, author, rating, reviews, price, and URL from the Amazon Kindle bestseller page using the `requests` and `beautifulsoup4` libraries."
*   **Prompt 2:** "The `requests` script only returned 30 books instead of 50. Can you modify the script to use Playwright so we can sequentially scroll to the bottom of the page in order to trigger the lazy-loaded DOM items?"
*   **Prompt 3:** "Write a Python helper function to safely convert raw review count strings like '2,345 ratings' into a clean numeric integer value using regex."
*   **Prompt 4:** "Modify the script so it sequentially loops through each extracted book URL, navigates to the product page, and uses BeautifulSoup to cleanly extract the book description from the `#bookDescription_feature_div` HTML block."
*   **Prompt 5:** "The publisher and publication date are located in an unordered list (`#detailBullets_feature_div`). Write logic to iterate through the list items and extract them, ensuring it handles cases where the date is structurally placed inside parenthesis next to the publisher."
*   **Prompt 6:** "Standardize extracted publication dates (which are returned variably like 'January 5, 2024' or 'March 3 2026') into a standard `YYYY-MM-DD` format string."
*   **Prompt 7:** "Handle missing DOM fields in the scraper gracefully. If an HTML element isn't found, store `None` rather than triggering an aggressive `AttributeError` exception."
*   **Prompt 8:** "Convert the final merged list of dictionaries into a Pandas DataFrame and export it as a CSV. Please ensure the 'Reviews' column doesn't export with a trailing '.0' floating-point artifact when `NaN` values are present."

---

## SECTION 3: BRIEF OBSERVATIONS

*   **Observation 1:** Higher-ranked books do not inherently correlate with massive cumulative review counts. While established tier-one bestsellers boast over 100k+ reviews, several books directly in the top 10 positions hold fewer than a few thousand reviews. This indicates that Amazon's Bestseller algorithm heavily weights near-term sales velocity ahead of aggregate historical sales.
*   **Observation 2:** Pre-orders command massive momentum in the Paranormal Romance category. Notably, several books occupying the most elite top 10 rankings are upcoming releases displaying precisely zero reviews and no ratings. The sheer volume of reader anticipation and advance purchases alone is enough to catapult completely unreleased titles directly to the peak of the Best Sellers list.
*   **Observation 3:** Select authors appear recurrently inside the top 100 list (e.g., Sarah J. Maas commands significant density in the top 10). This indicates notably strong series read-through rates—when consumers purchase the initial entry in a romantasy series, the conversion rate to immediately purchase subsequent sequels is incredibly high, organically surfacing the entire backlist onto the active bestseller page simultaneously.
