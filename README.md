# Amazon Kindle Bestseller Extractor — Paranormal Romance

A Python data-extraction pipeline that scrapes the **Amazon Kindle Best Sellers – Paranormal Romance** page and produces clean, structured output files.

## What the Pipeline Does

This project is structured as a mini data pipeline with three modular scripts:

1. **`scripts/extract_bestsellers.py`**: Uses Playwright to scroll and capture all 100 books from the lazy-loaded Amazon bestseller list, extracting basic metrics (Rank, Title, Author, Rating, Reviews, Price, URL). Saves to `data/raw/bestsellers.json`.
2. **`scripts/extract_book_details.py`**: Iterates through the extracted URLs, visits each product page, and extracts the Description, Publisher, and Publication Date. Saves to `data/raw/book_details.json`.
3. **`scripts/clean_dataset.py`**: Merges the raw data, cleans the formatting (converting string ratings/prices to floats, standardizing date formats), and exports the final 10-column dataset.

## How to Install

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

## How to Run

```bash
python scripts/extract_bestsellers.py
python scripts/extract_book_details.py
python scripts/clean_dataset.py
```

## Project Structure

```text
pocketfm_romantasy_assignment/
├── scripts/
│   ├── extract_bestsellers.py
│   ├── extract_book_details.py
│   └── clean_dataset.py
├── data/
│   ├── raw/
│   │   ├── bestsellers.json
│   │   └── book_details.json
│   ├── processed/
│   │   └── bestsellers_part1.csv
│   └── final/
│       └── romantasy_books_dataset.csv
├── docs/
│   └── process_approach.docx
├── prompts/
│   └── ai_prompt_log.md
├── requirements.txt
└── README.md
```
