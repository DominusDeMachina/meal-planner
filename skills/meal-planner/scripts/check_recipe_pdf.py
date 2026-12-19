#!/usr/bin/env python3
"""Compare a finished PDF's recipe links and photos with the planned cards, offline."""

import argparse
import json
from pathlib import Path
import unicodedata

from recipe_source import web_url


def normalized(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def validate_cards(cards, expected, page_count):
    if not isinstance(cards, list) or not cards or len(cards) != expected:
        raise ValueError(f"Expected a JSON array with {expected} sourced cards")
    for number, row in enumerate(cards, 1):
        if not isinstance(row, dict):
            raise ValueError(f"Card {number} must be an object")
        page, title = row.get("page"), row.get("title")
        if type(page) is not int or not 1 <= page <= page_count:
            raise ValueError(f"Card {number} has an invalid page")
        if not isinstance(title, str) or not normalized(title) or not web_url(row.get("url")):
            raise ValueError(f"Card {number} needs a title and an HTTP(S) recipe URL")
        if any(type(row.get(key, False)) is not bool for key in ("photo", "repeat")):
            raise ValueError(f"Card {number} needs boolean photo and repeat flags")


def linked_cards(page):
    """Classify URI annotations by the underlying raster image or title text."""
    images = page.get_image_info(hashes=True)
    titles, pictures = [], []
    for link in page.get_links():
        uri = link.get("uri")
        if not uri:
            continue
        box = link["from"]
        for image in images:
            x0, y0, x1, y1 = image["bbox"]
            if box.contains(((x0 + x1) / 2, (y0 + y1) / 2)):
                pictures.append((uri, box, image["digest"]))
                break
        else:
            titles.append((uri, box, normalized(page.get_textbox(box))))
    return titles, pictures


def check(document, cards):
    errors = []
    destinations, titles, photos = set(), set(), set()
    pages = {}
    linked_positions = {}
    linked_titles = linked_photos = 0
    for number, row in enumerate(cards, 1):
        page, url = row["page"], row["url"]
        title, key = normalized(row["title"]), web_url(url)
        label = f"Card {number}, page {page}"
        if row.get("repeat"):
            if key not in destinations:
                errors.append(f"{label} marked as a repeat without an earlier source")
        elif key in destinations or title in titles:
            errors.append(f"{label} repeats a title or recipe URL")
        destinations.add(key)
        titles.add(title)
        if page not in pages:
            pages[page] = linked_cards(document[page - 1])
        text_links, picture_links = pages[page]
        heading = next((item for item in text_links if item[0] == url and item[2] == title), None)
        if heading:
            text_links.remove(heading)
            linked_titles += 1
        else:
            errors.append(f"{label} missing title link or wrong title or URL")
        if not row.get("photo", True):
            continue
        picture = next((item for item in picture_links if item[0] == url), None)
        if not picture:
            errors.append(f"{label} missing photo link or wrong URL")
            continue
        picture_links.remove(picture)
        linked_photos += 1
        if heading:
            linked_positions.setdefault(page, []).append((heading[1].y0, picture[1].y0))
        digest = picture[2]
        if digest in photos and not row.get("repeat"):
            errors.append(f"{label} reuses a photo")
        photos.add(digest)

    # Cards are stacked vertically. Reversed picture order catches crossed targets
    # even when every URL occurs exactly twice on the same page.
    for page, pairs in linked_positions.items():
        picture_tops = [top for _, top in sorted(pairs)]
        if picture_tops != sorted(picture_tops):
            errors.append(f"Page {page} photo links are out of title order")

    return dict(cards=len(cards), unique_sources=len(destinations), linked_titles=linked_titles,
                linked_photos=linked_photos, unique_photos=len(photos), errors=errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("cards", type=Path, help="Local JSON array of page, title, url and optional photo/repeat flags")
    parser.add_argument("--expected", type=int, required=True, help="Number of planned sourced cards")
    args = parser.parse_args()
    try:
        import pymupdf
    except ImportError:
        parser.error("This optional check requires PyMuPDF. See references/menu-delivery.md.")
    try:
        cards = json.loads(args.cards.read_text(encoding="utf-8"))
        with pymupdf.open(args.pdf) as document:
            if not document.is_pdf or document.needs_pass:
                raise ValueError("Provide a readable PDF")
            validate_cards(cards, args.expected, len(document))
            report = check(document, cards)
    except (OSError, RuntimeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    return int(bool(report["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
