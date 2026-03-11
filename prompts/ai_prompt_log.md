# AI PROMPT LOG

AI tools were used iteratively to accelerate development, troubleshoot DOM behaviors, and write clean regex logic.

*   **Prompt 1:** "Write a Python script to scrape rank, title, author, rating, reviews, price, and URL from the Amazon Kindle bestseller page using the `requests` and `beautifulsoup4` libraries."
*   **Prompt 2:** "The `requests` script only returned 30 books instead of 50. Can you modify the script to use Playwright so we can scroll to the bottom of the page and trigger the lazy-loaded items?"
*   **Prompt 3:** "Write a Python function to convert review counts like '2,345 ratings' into a clean numeric integer value using regex."
*   **Prompt 4:** "Modify the script so it loops through each extracted book URL, visits the product page, and uses BeautifulSoup to extract the book description from `#bookDescription_feature_div`."
*   **Prompt 5:** "The publisher and publication date are located in an unordered list (`#detailBullets_feature_div`). Write logic to iterate through the list items and extract them, handling cases where the date is inside parenthesis next to the publisher."
*   **Prompt 6:** "Standardize publication dates like 'January 5, 2024' or 'March 3 2026' into a standard YYYY-MM-DD string format."
*   **Prompt 7:** "Handle missing fields in the scraper gracefully. If an element isn't found, store `None` instead of throwing an AttributeError."
*   **Prompt 8:** "Convert the final list of dictionaries into a pandas DataFrame and export it as a CSV. Ensure the 'Reviews' column doesn't export with a trailing '.0' decimal when NaNs are present."
