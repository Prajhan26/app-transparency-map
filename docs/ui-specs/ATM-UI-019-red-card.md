# ATM-UI-019 · Red card instead of the 🚩 emoji (+ referee cat)
**Status:** shipped

**Why:** the 🚩 emoji looked cheap next to the rest of the design.
**What:**
- Every 🚩 (12 places: section 03 intro, filter "Only apps with a gap", column header, chips, card pills, card tabs, footnote) is replaced by a drawn **red card**: `.rc` — 0.62×0.86em, radius 0.14em, #EF3B2D, rotated −12°, tiny shadow. Scales with the text, crisp everywhere.
- Share card: the "Never told me" tab icon is a drawn red card too.
- The **referee cat** (holding a red card, `assets/referee-cat.jpg`, compressed to 320px / 12 KB) sits next to the section 03 title (64px, white tile, tilted −4°) and next to the "Asks for, but never told you" column header (44px).
**Locked section 02:** untouched (it had no flags).
**Open item:** confirm rights to the referee-cat image.
**Test harness fix (same change):** `_tests.html` now loads the page and data with a cache-busting query, so it can't pass against a stale copy; 40 checks run.
