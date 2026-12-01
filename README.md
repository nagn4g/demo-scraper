# Demo Scraper — Book Listings (Portfolio Sample)

A small, working example of the scraping gig: a Python scraper that
collects public book listings into clean CSV / JSON files.

**Target site:** [books.toscrape.com](https://books.toscrape.com/) —
a practice site built specifically for learning web scraping
(no login, no paywall, public data only).

## What it does

- Scrapes title, price, star rating, availability and product URL
- Handles pagination (default: 5 pages = 100 books)
- Retries transient failures, 1-second polite delay between pages
- Writes `books.csv` and `books.json`

## How to run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scraper.py            # 5 pages, 100 books
.venv/bin/python scraper.py --pages 2  # fewer pages, for a quick test
```

## Sample output (`books.csv`)

| title | price | rating_stars | availability | url |
|---|---|---|---|---|
| A Light in the Attic | £51.77 | 3 | In stock | https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html |
| Tipping the Velvet | £53.74 | 1 | In stock | … |

## What a client gets (same pattern, their site)

- A Python script built for their target site (BeautifulSoup / Playwright)
- Clean, structured output (CSV, JSON, or Excel)
- Pagination, retries and basic anti-bot handling
- A short README on how to re-run the script

## Scope note

Public data only. I do not scrape sites that require login to private
accounts, bypass paywalls, or violate a site's terms of service.
