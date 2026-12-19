# Delivering a usable menu

Derive the overview, daily cards, prep schedule, shopping and portion summary from the same meal records. Choose the simplest format that meets the request. For a multi-day plan with file tools, build and attach an interactive PDF by default. Give a short summary in chat. If the user wants plain text or another format, carry the useful content into it and omit PDF mechanics.

## Contents

- **Overview.** State duration, diners, meals per day, agreed constraints, period averages when tracking and how to use the document. For longer plans group the day links by week with a representative dish. Link to shopping, kitchen notes and the portion table. Put work needed before day one here.
- **Kitchen guide.** Define weighing conventions for raw edible ingredients, dry grains, cooked and drained items, oils and drinks. Include only relevant equipment, practical settings and batch constraints. Check model-specific instructions against the maker's documentation and consequential cooking, storage and reheating advice against current official food-safety guidance. Link to those sources. Avoid guessing settings, safe temperatures or pressure-release procedures.
- **Daily pages.** Aim for one readable page per day, allowing extra space when necessary. Show the day's totals, meals in eating order and reminders for tomorrow. For each meal include a linked dish title, matching linked photo, source credit, total served weight, estimated time, equipment and mode, quantities and a short numbered method. Include component weights, added liquid, when to turn or stir and how to tell it is done. Distinguish active time, elapsed time and advance prep. Keep ingredients and steps together. Say once that photos show the originals and the written recipes are adapted.
- **Batch preparation.** For soaked, marinated, chilled or pre-cooked components schedule a reminder on the preceding day or earlier as necessary, including across week boundaries. Give a dry or raw amount, expected cooked yield, portions to reserve, linked days of use and storage or thawing instructions. Link the ingredient on the meal card back to its prep instructions. For an overnight breakfast show the work the night before and the minutes in the morning.
- **Shopping.** Group each week's actual needs by aisle. Include labeled pack sizes, amounts used, whole packages to buy and usable carryover. Keep optional replacements separate. Use individually selectable checkboxes with unique names in an interactive document.
- **Serving summary.** For longer menus give a compact table of finished weights by day and slot, with day links, rounded totals when tracking and any product assumptions that materially change portions. Identify label values, approximations and food composition sources.
- **Existing documents.** Preserve useful layout, bookmarks, unrelated appendices and working fields on revision. Keep a checkmark only if it still refers to the same item. Remove stale targets, labels, links and reminders. Do not introduce medication lists, exercise logs, identifying details or maps into a new menu by default. Save a separate version unless asked to overwrite.

## Verify the finished file

1. Reconcile all slots against the plan, verify [recipe sources](recipe-search.md) and run the [calculation checks](menu-math.md). Count distinct recipes, working source pages and usable photos separately. Explain intentional repeats or missing coverage.
2. Check that the **title and the picture** each open the same verified recipe page. Test the contents, day links, bookmarks, next and previous links, shopping and batch cross-links in the final file. Exercise checkboxes on a disposable copy. Compare revised pages against unaffected originals.
3. Render every page and review the result for cut-off content, overlaps, distorted pictures, hidden ingredients and missing glyphs. Embed an appropriate font for the user's language. Inspect dense pages at reading size and fix layout issues before delivery. No invisible placeholders or text squeezed to fit.
4. Deliver the actual file or the requested inline format. Mention any unsupported features or unverified links. Keep working files, source photos and the user's records outside the distributable skill.

### Optional offline PDF check

For a generated PDF with vertically stacked cards, text titles and embedded raster photos, use Python with PyMuPDF (`pymupdf`) if available. Create a temporary JSON array **from the planned cards** in reading order, independent of the exported PDF. Use one-based physical page numbers, exact displayed titles and final recipe URLs.

```json
[
  {"page": 3, "title": "Pear and oat bowl", "url": "https://example.org/oat-bowl/"},
  {"page": 3, "title": "Bean salad", "url": "https://example.org/salad/", "photo": false}
]
```

Set `photo` to false only for a disclosed missing photo. Mark a later planned repeat with `"repeat": true`. Supply the number of sourced cards expected across all days, including repeats. Reconcile any unsourced slots separately.

```sh
python3 scripts/check_recipe_pdf.py menu.pdf cards.json --expected 2
```

The check compares link targets, linked titles and photo regions with the plan. It flags reused images and duplicate destinations. It cannot establish authorship, live access, the subject of a photo or nutritional accuracy. Verify these separately. If the PDF library is unavailable or the layout uses different annotations, inspect the same items with available tools.
