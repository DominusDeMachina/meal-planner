#!/usr/bin/env python3
"""Read recipe metadata from saved HTML without fetching or executing the page."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote_plus, urljoin, urlsplit

TRACKING = {"fbclid", "gclid", "dclid", "msclkid", "mc_cid", "mc_eid", "igshid"}


def clean(value):
    return " ".join(value.split()) if isinstance(value, str) else ""


def web_url(value, base=""):
    """Keep the original encoding, order and repeated keys of meaningful parameters."""
    if not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    if "\\" in value or any(ord(c) < 32 for c in value):
        return None
    try:
        raw = urlsplit(value)
        if (raw.scheme or value.startswith("//")) and not raw.netloc:
            return None
        parts = urlsplit(urljoin(base, value))
        if (parts.scheme not in ("http", "https") or not parts.hostname
                or parts.username is not None or any(c.isspace() for c in parts.netloc)):
            return None
        _ = parts.port  # Raises ValueError for malformed ports.
    except ValueError:
        return None
    kept = []
    for param in parts.query.split("&"):
        key = unquote_plus(param.partition("=")[0]).lower()
        if param and not key.startswith("utm_") and key not in TRACKING:
            kept.append(param)
    return parts._replace(query="&".join(kept), fragment="").geturl()


def items(value):
    return value if isinstance(value, list) else [value]


def nodes(value):
    if isinstance(value, dict):
        if "@type" in value or "@id" in value:
            yield value
        for child in value.values():
            yield from nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from nodes(child)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.canonical = None
        self.title = ""
        self.in_title = False
        self.script = None
        self.objects = []

    def handle_starttag(self, tag, attrs):
        a = {key: value or "" for key, value in attrs}
        if tag == "script" and a.get("type", "").split(";")[0].strip().lower() == "application/ld+json":
            self.script = ""
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            key = (a.get("property") or a.get("name", "")).lower()
            if a.get("content"):
                self.meta.setdefault(key, clean(a["content"]))
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonical = self.canonical or a.get("href")

    def handle_data(self, data):
        if self.script is not None:
            self.script += data
        elif self.in_title:
            self.title += data

    def handle_endtag(self, tag):
        if tag == "script" and self.script is not None:
            try:
                self.objects.extend(list(nodes(json.loads(self.script))))
            except (ValueError, RecursionError):
                pass  # A broken block should not hide other usable metadata.
            self.script = None
        elif tag == "title":
            self.in_title = False


def steps(value):
    count = 0
    for step in items(value):
        if isinstance(step, dict) and "itemListElement" in step:
            count += steps(step["itemListElement"])
        elif clean(step.get("text") if isinstance(step, dict) else step):
            count += 1
    return count


def extract(html, url):
    page = Page()
    page.feed(html)
    page.close()
    recipes = [obj for obj in page.objects
               if any(clean(t).rstrip("/").split("/")[-1] == "Recipe"
                      for t in items(obj.get("@type")))]
    result = dict(url=url, canonical=web_url(page.canonical, url), title=None,
                  credit=None, photo=None, ingredients_count=0, steps_count=0,
                  recipe_count=len(recipes))
    if len(recipes) > 1:
        return result

    # Resolve local references, e.g. an author or ImageObject in the same graph.
    index = {obj["@id"]: obj for obj in page.objects
             if isinstance(obj.get("@id"), str) and len(obj) > 1}

    def resolve(obj):
        if isinstance(obj, dict) and isinstance(obj.get("@id"), str):
            return {**index.get(obj["@id"], {}), **obj}
        return obj

    def names(value):
        found = []
        for obj in map(resolve, items(value)):
            name = clean(obj.get("name") if isinstance(obj, dict) else obj)
            if name:
                found.append(name)
        return ", ".join(found)

    def photo(value):
        for obj in map(resolve, items(value)):
            candidates = [obj.get("contentUrl"), obj.get("url")] if isinstance(obj, dict) else [obj]
            for candidate in candidates:
                link = web_url(candidate, url)
                if link:
                    return link

    recipe = recipes[0] if recipes else {}
    meta = page.meta
    result.update(
        title=clean(recipe.get("name")) or meta.get("og:title") or clean(page.title) or None,
        credit=names(recipe.get("author")) or meta.get("author")
        or names(recipe.get("publisher")) or meta.get("og:site_name") or None,
        photo=photo(recipe.get("image")) or photo(meta.get("og:image"))
        or photo(meta.get("og:image:url")),
        ingredients_count=sum(bool(clean(i)) for i in items(recipe.get("recipeIngredient"))),
        steps_count=steps(recipe.get("recipeInstructions")),
    )
    return result


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Verify the dish, source, credit and photo manually. Multiple recipes "
               "suppress dish metadata. Counts describe structured data only.")
    parser.add_argument("html", type=Path, help="Local UTF-8 HTML file from a public recipe page")
    parser.add_argument("url", help="Actual final HTTP(S) URL after redirects")
    args = parser.parse_args()
    url = web_url(args.url)
    if not url:
        parser.error("Provide a valid final HTTP(S) URL without credentials.")
    try:
        html = args.html.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    try:
        result = extract(html, url)
    except AssertionError:  # HTMLParser rejects some malformed declarations.
        parser.error("Malformed HTML declaration.")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
