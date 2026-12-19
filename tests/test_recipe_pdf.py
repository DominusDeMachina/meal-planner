"""Exercise the PDF audit with entirely synthetic, temporary documents."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

try:
    import pymupdf as pdf
except ImportError:
    pdf = None

SCRIPT = Path(__file__).resolve().parents[1] / "skills/meal-planner/scripts/check_recipe_pdf.py"


@unittest.skipIf(pdf is None, "optional PDF tests require PyMuPDF")
class RecipePDFTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.menu = self.directory / "menu.pdf"
        self.rows = [
            dict(page=1, title="Oat bowl", url="https://example.org/oats/"),
            dict(page=1, title="Bean salad", url="https://example.org/beans/"),
        ]

    def render(self, pictures=(0, 1), same_photo=False):
        with pdf.open() as doc:
            page = doc.new_page()
            for index, row in enumerate(self.rows):
                y = 55 + index * 160
                page.insert_text((32, y), row["title"])
                page.insert_link(dict(kind=pdf.LINK_URI, uri=row["url"],
                                      **{"from": pdf.Rect(28, y - 16, 200, y + 6)}))
                if pictures[index] is None:
                    continue
                image = pdf.Pixmap(pdf.csRGB, (0, 0, 30, 30), False)
                image.clear_with(30 if same_photo else 30 + index * 100)
                rect = pdf.Rect(320, y, 400, y + 80)
                page.insert_image(rect, pixmap=image)
                page.insert_link(dict(kind=pdf.LINK_URI, uri=self.rows[pictures[index]]["url"],
                                      **{"from": rect}))
            doc.save(self.menu)

    def audit(self, expected=2, status=0):
        manifest = self.directory / "plan.json"
        manifest.write_text(json.dumps(self.rows), encoding="utf-8")
        run = subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.menu),
                              str(manifest), "--expected", str(expected)],
                             capture_output=True, text=True, timeout=20)
        self.assertEqual(run.returncode, status, run.stdout + run.stderr)
        self.assertNotIn("Traceback", run.stderr)
        if status != 2:
            return json.loads(run.stdout)

    def test_complete_links(self):
        self.render()
        self.assertEqual(self.audit(), dict(cards=2, unique_sources=2, linked_titles=2,
                                            linked_photos=2, unique_photos=2, errors=[]))

    def test_swapped_photo_targets(self):
        self.render(pictures=(1, 0))
        self.assertTrue(self.audit(status=1)["errors"])

    def test_missing_picture_requires_disclosure(self):
        self.render(pictures=(0, None))
        self.assertTrue(self.audit(status=1)["errors"])
        self.rows[1]["photo"] = False
        self.assertEqual(self.audit()["linked_photos"], 1)

    def test_identical_photo_for_distinct_dishes(self):
        self.render(same_photo=True)
        self.assertTrue(self.audit(status=1)["errors"])

    def test_planned_repeat(self):
        self.rows[1] = self.rows[0].copy()
        self.render(same_photo=True)
        self.assertTrue(self.audit(status=1)["errors"])
        self.rows[1]["repeat"] = True
        self.assertEqual(self.audit()["unique_sources"], 1)

    def test_wrong_title_and_missing_card(self):
        self.render()
        self.rows[0]["title"] = "Pear toast"
        self.assertEqual(self.audit(status=1)["linked_titles"], 1)
        self.audit(expected=3, status=2)


if __name__ == "__main__":
    unittest.main()
