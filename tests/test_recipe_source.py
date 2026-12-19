"""Offline recipe metadata CLI tests using only synthetic HTML."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/meal-planner/scripts/recipe_source.py"
URL = "https://example.org/dishes/sample/"


def block(data):
    return '<script type="application/ld+json; charset=UTF-8">' + json.dumps(data) + '</script>'


class RecipeSourceTests(unittest.TestCase):
    def cli(self, html, url=URL, fail=False):
        with tempfile.TemporaryDirectory() as directory:
            page = Path(directory) / "sample.html"
            page.write_text(html, encoding="utf-8")
            result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(page), url],
                                    capture_output=True, text=True, timeout=10)
        if fail:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            self.assertNotIn("Traceback", result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_graph_and_relative_links(self):
        html = '<link rel="canonical" href="../preferred/?utm_campaign=x&amp;id=4#top">'
        html += '<meta property="og:title" content="Generic page">'
        html += block({"@graph": [
            {"@type": "Person", "@id": "#author", "name": "Author A"},
            {"@type": "ImageObject", "@id": "#photo", "contentUrl": "/image.jpg"},
            {"@type": ["Thing", "https://schema.org/Recipe"], "name": "Sample dish",
             "author": [{"@id": "#author"}, "Author B"], "publisher": {"name": "Site"},
             "image": [{"@id": "#photo"}, "other.jpg"],
             "recipeIngredient": ["Ingredient A", "Ingredient B", ""],
             "recipeInstructions": [
                 {"@type": "HowToSection", "name": "Prep", "itemListElement": [
                     {"@type": "HowToStep", "text": "Instruction one"},
                     {"@type": "HowToStep", "text": "Instruction two"}]},
                 "Instruction three"]},
        ]})
        query = "?UTM_medium=test&v=a%2Bb&fbclid=test&v=b+c#notes"
        self.assertEqual(self.cli(html, URL + query), {
            "url": URL + "?v=a%2Bb&v=b+c", "canonical": "https://example.org/dishes/preferred/?id=4",
            "title": "Sample dish", "credit": "Author A, Author B",
            "photo": "https://example.org/image.jpg", "ingredients_count": 2,
            "steps_count": 3, "recipe_count": 1,
        })

    def test_malformed_block_and_open_graph(self):
        html = """
        <script type="application/ld+json">{bad}</script>
        <script>{"@type": "Recipe"}</script>
        <link rel="canonical" href="https://user:pass@example.org/">
        <meta property="og:title" content="Oats &amp; fruit">
        <meta property="og:site_name" content="Sample Kitchen">
        <meta property="og:image" content="//media.example.org/sample.jpg">
        """
        self.assertEqual(self.cli(html), {
            "url": URL, "canonical": None, "title": "Oats & fruit", "credit": "Sample Kitchen",
            "photo": "https://media.example.org/sample.jpg", "ingredients_count": 0,
            "steps_count": 0, "recipe_count": 0,
        })

    def test_incomplete_recipe_and_invalid_fields(self):
        html = '<title>  Sample   title </title><script type="application/ld+json">{</script>'
        html += block([{"@type": "Recipe", "author": {"@id": []},
                        "publisher": {"name": "Sample Press"},
                        "image": ["data:image/png;base64,abc", "javascript:void(0)", "https://",
                                  "https://user@example.org/", {"url": "photo.jpg"}],
                        "recipeIngredient": [None, 42], "recipeInstructions": [{}, " "]}])
        self.assertEqual(self.cli(html), {
            "url": URL, "canonical": None, "title": "Sample title", "credit": "Sample Press",
            "photo": URL + "photo.jpg", "ingredients_count": 0, "steps_count": 0,
            "recipe_count": 1,
        })

    def test_single_values_and_tracking_cleanup(self):
        html = block({"@type": "Recipe", "author": {"name": "Author"},
                      "image": "pic.jpg?width=900&gclid=ad",
                      "recipeInstructions": "One step", "recipeIngredient": "One item"})
        data = self.cli(html)
        self.assertEqual(data["photo"], URL + "pic.jpg?width=900")
        self.assertEqual(data["credit"], "Author")
        self.assertEqual((data["ingredients_count"], data["steps_count"]), (1, 1))

    def test_multiple_dishes_suppress_metadata(self):
        html = '<meta property="og:title" content="Dish A">'
        html += block({"@type": "Recipe", "name": "Dish A", "recipeIngredient": ["A"]})
        html += block({"mainEntity": {"@type": "Recipe", "author": "B", "image": "b.jpg",
                                      "recipeInstructions": "Instruction B"}})
        self.assertEqual(self.cli(html), {
            "url": URL, "canonical": None, "title": None, "credit": None, "photo": None,
            "ingredients_count": 0, "steps_count": 0, "recipe_count": 2,
        })

    def test_invalid_final_urls(self):
        for url in ("file:///sample.html", "//example.org", "https://user@example.org",
                    "https://example.org:bad", "https://[broken"):
            with self.subTest(url=url):
                self.cli("", url, fail=True)


if __name__ == "__main__":
    unittest.main()
