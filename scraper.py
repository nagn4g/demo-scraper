#!/usr/bin/env python3
"""Demo scraper — portfolio sample for Fiverr / Upwork gigs.

Scrapes public book listings from books.toscrape.com, a practice site
built specifically for learning web scraping (no login, no paywall).
Extracts title, price, star rating, availability and product URL,
with pagination, retries and polite rate-limiting.

Usage:
    python scraper.py [--pages N] [--out DIR]
    Defaults: 5 pages (100 books), output to the script's folder.

Output: books.csv and books.json
Requires: requests, beautifulsoup4  (pip install -r requirements.txt)
"""

import argparse
import csv
import json
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
CATALOGUE_URL = urljoin(BASE_URL, "catalogue/page-{}.html")

RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 "
        "portfolio-demo-scraper/1.0"
    )
}


def fetch(session: requests.Session, url: str, tries: int = 3) -> str:
    """GET with retries on transient errors; raises on final failure."""
    last_exc = None
    for attempt in range(1, tries + 1):
        try:
            resp = session.get(url, headers=HEADERS, timeout=20)
            resp.raise_for_status()
            # Site sends no charset header, so requests defaults to
            # ISO-8859-1 and mangles £ -> Â£; apparent encoding is utf-8.
            resp.encoding = resp.apparent_encoding
            return resp.text
        except requests.RequestException as exc:  # noqa: BLE001 - retry then raise
            last_exc = exc
            time.sleep(2 * attempt)
    raise last_exc  # pylint: disable=raising-bad-type


def parse_page(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for article in soup.select("article.product_pod"):
        title = article.h3.a["title"].strip()
        price = article.select_one("p.price_color").get_text(strip=True)
        rating_class = article.select_one("p.star-rating")["class"]
        rating = next(
            (RATINGS[c] for c in rating_class if c in RATINGS), None
        )
        availability = article.select_one(
            "p.instock.availability"
        ).get_text(strip=True)
        url = urljoin(BASE_URL, "catalogue/" + article.h3.a["href"])
        books.append(
            {
                "title": title,
                "price": price,
                "rating_stars": rating,
                "availability": availability,
                "url": url,
            }
        )
    return books


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, default=5,
                        help="catalogue pages to scrape (default 5 = 100 books)")
    parser.add_argument("--out", type=Path, default=Path(__file__).parent,
                        help="output directory (default: script folder)")
    args = parser.parse_args()

    all_books: list[dict] = []
    with requests.Session() as session:
        for page in range(1, args.pages + 1):
            html = fetch(session, CATALOGUE_URL.format(page))
            books = parse_page(html)
            if not books:
                print(f"page {page}: no books found, stopping")
                break
            all_books.extend(books)
            print(f"page {page}: {len(books)} books")
            time.sleep(1)  # polite rate-limiting

    args.out.mkdir(parents=True, exist_ok=True)
    csv_path = args.out / "books.csv"
    json_path = args.out / "books.json"
    fields = ["title", "price", "rating_stars", "availability", "url"]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(all_books)
    json_path.write_text(
        json.dumps(all_books, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"done: {len(all_books)} books -> {csv_path.name}, {json_path.name}")


if __name__ == "__main__":
    main()
