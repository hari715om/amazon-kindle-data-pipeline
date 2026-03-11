# Process / Approach Note

### 1. Tools Used
To build this data extraction pipeline, I selected the following technology stack:
*   **Python**: Chosen for its robust ecosystem of data extraction and manipulation libraries.
*   **Playwright**: Selected over `requests` because Amazon lazy-loads books 31-50 on the bestseller page using JavaScript scroll events. Playwright provides a headless Chromium browser capable of executing JavaScript and scrolling to capture all 100 books.
*   **BeautifulSoup & lxml**: Chosen for fast, reliable parsing of the fully-rendered HTML DOM.
*   **Pandas**: Utilized to structure the extracted list of dictionaries into a clean DataFrame, handle missing values (NaNs), and export the final CSV.
*   **AI Tools (Claude 3.5 Sonnet / Antigravity Agent)**: Used iteratively to generate boilerplate extraction code, identify CSS selectors, write regex for data cleaning, and troubleshoot lazy-loading edge cases.

### 2. Workflow Overview
The pipeline executes the following step-by-step workflow:
*   **Step 1:** Use Playwright to access the Amazon Kindle bestseller page for the Paranormal Romance category.
*   **Step 2:** Scroll the page programmatically to trigger lazy-loading. Extract structured metadata (rank, title, author, rating, review count, price, and URL) for all 50 books on Page 1, then repeat for Page 2.
*   **Step 3:** Store this initial data in a structured intermediate list of dictionaries.
*   **Step 4:** Iterate through the dataset and use Playwright to visit each individual book product page using the extracted URLs.
*   **Step 5:** Extract additional metadata from each product page, specifically the description, publisher, and publication date using CSS selectors.
*   **Step 6:** Clean and normalize the data via Python functions and Regex:
    *   Convert rating strings (e.g., "4.6 out of 5 stars") to numeric floats (`4.6`).
    *   Remove commas from review counts and convert to integer (`2,345` → `2345`).
    *   Strip currency symbols from prices and convert to float (`$4.99` → `4.99`).
    *   Standardize varying publication dates into a `YYYY-MM-DD` format using Python's `datetime` module.
*   **Step 7:** Load the final dataset into a Pandas DataFrame, cast nullable integers, and export into the required `romantasy_books_dataset.csv` file.

### 3. Challenges / Edge Cases
Several realistic issues were encountered and resolved during extraction:
*   **Lazy Loading & Incomplete Data:** The `requests` library only returned 30 books per page. I solved this by transitioning to Playwright and implementing a `window.scrollBy` loop to trigger all 50 items.
*   **Missing Ratings & Reviews (Pre-Orders):** Highly anticipated upcoming releases appear on the bestseller list but have no ratings or reviews. The script handles this by implementing conditional extraction logic, explicitly storing `None` (which Pandas handles as `NaN` or `<NA>`) when elements are missing.
*   **Inconsistent HTML Structure on Product Pages:** Publisher and publication dates were not consistently located in the same DOM nodes across all books. I implemented layered fallbacks, checking `#detailBullets_feature_div` first, then `#productDetailsTable`, and applying Regex to extract the date when it was merged into the Publisher string (e.g., "Publisher (March 3, 2026)").
*   **Geolocation Pricing Variance:** Depending on the execution server's location, Amazon serves different currencies (e.g., INR instead of USD). The price extraction regex strips all alphabetical text and symbols to safely extract the raw float regardless of currency.

### 4. How the Workflow Could Scale
To scale this script from a single local execution into an enterprise-grade data pipeline:
*   **Parameterize and Automate Page Traversal:** The script can be updated to accept a list of category URLs (or scrape the category menu itself) to loop through multiple bestseller lists.
*   **Distributed Async Execution:** Transition from `sync_playwright` to `async_playwright` to fetch individual book pages concurrently. At high scale, the workflow should be distributed across containerized workers using Docker deployed on a cloud platform pulling URLs from a message queue (AWS SQS, RabbitMQ).
*   **Proxy Rotation & Anti-Bot Evasion:** Amazon aggressively throttles high-volume automated requests. The pipeline requires integration with a premium rotating residential proxy pool and browser fingerprint evasion tools (like Undetected-Chromedriver or Puppeteer-Stealth).
*   **Modern Data Storage:** Instead of flat CSV exports, the pipeline should write directly to an append-only relational database (e.g., PostgreSQL) or an object-storage data lake (AWS S3) to track historical rank volatility over time.
*   **Scheduling:** Deploy the script via Apache Airflow or AWS EventBridge to run as a scheduled daily cron job.

---

## BRIEF OBSERVATIONS

*   **Observation 1:** Higher ranked books do not always correlate with massive review counts. While legacy bestsellers have 100k+ reviews, several books in the top 10 have fewer than a few thousand reviews, indicating that Amazon's algorithm heavily weights recent sales velocity rather than total historical sales.
*   **Observation 2:** Pre-orders command massive power in this category. Several books in the top rankings are upcoming releases with exactly zero reviews and no ratings. The anticipation and advance purchases alone are enough to catapult them to the very top of the Best Sellers list.
*   **Observation 3:** Several authors appear multiple times in the top 100 list (e.g., Sarah J. Maas dominates the top 10). This indicates strong series read-through rates—when readers buy the first book in a romantasy series, they are highly likely to immediately purchase the sequels, surfacing the entire series onto the bestseller page.
