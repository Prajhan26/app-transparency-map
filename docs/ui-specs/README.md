# UI specs — App Transparency Map

Every UI change gets one spec file: `ATM-UI-<number>-<short-name>.md` (experiments: `ATM-EXP-<number>-…`).
Each spec says what changed, why, the exact copy, the rules it must keep, and how it is checked.
Status: `shipped` (on main / in dist), `experiment` (own branch), `proposed`.

| Spec | Name | Status |
|---|---|---|
| [ATM-UI-001](ATM-UI-001-editorial-base.md) | Editorial base design | shipped |
| [ATM-UI-002](ATM-UI-002-drill-downs.md) | Every number opens its apps | shipped · 🔒 locked |
| [ATM-UI-003](ATM-UI-003-opening-told-vs-built.md) | Opening: told you vs built | shipped |
| [ATM-UI-004](ATM-UI-004-picker-search-first.md) | Picker: search first | shipped |
| [ATM-UI-005](ATM-UI-005-hero-other-apps.md) | Hero card: say + built, told-vs-built tile | shipped · 🔒 locked |
| [ATM-UI-006](ATM-UI-006-hobbylm-links.md) | HobbyLM-Embed links + Built-with block | shipped |
| [ATM-UI-007](ATM-UI-007-opening-polish.md) | Opening polish: “I agree” + image + tighter type | shipped |
| [ATM-UI-008](ATM-UI-008-fact-slider.md) | Word-for-word cards as a slider | shipped |
| [ATM-UI-009](ATM-UI-009-map-rings-filters.md) | Map: built-to rings in each cell + filters | replaced by 014 (filters kept) |
| [ATM-UI-010](ATM-UI-010-app-cards.md) | App cards (Every app, side by side) | shipped |
| [ATM-UI-011](ATM-UI-011-possible-gaps.md) | Old-report gaps shown as possible gaps | shipped |
| [ATM-UI-012](ATM-UI-012-headline-highlights.md) | Key words highlighted in slider headlines | shipped |
| [ATM-UI-013](ATM-UI-013-slider-heading.md) | Big heading above the word-for-word slider | shipped |
| [ATM-UI-014](ATM-UI-014-plain-comparison.md) | Section 03 in plain words | shipped |
| [ATM-UI-015](ATM-UI-015-what-you-can-do.md) | What you can do right now | shipped |
| [ATM-UI-016](ATM-UI-016-share-card.md) | Make my card (shareable image) | shipped |
| [ATM-UI-017](ATM-UI-017-premium-card.md) | Share card: simpler + premium; step 2 highlight | shipped |
| [ATM-UI-018](ATM-UI-018-reference-card.md) | Share card in the reference card's proportions | shipped |
| [ATM-UI-019](ATM-UI-019-red-card.md) | Red card instead of 🚩, referee cat | shipped |
| [ATM-UI-020](ATM-UI-020-exact-reference-values.md) | Share card: exact reference values | shipped |
| [ATM-UI-021](ATM-UI-021-trackers-list.md) | Section 04: trackers as a ranked list | shipped |
| [ATM-UI-022](ATM-UI-022-fullbleed-card.md) | Share card: full-bleed dark reference | shipped |
| [ATM-EXP-001](ATM-EXP-001-build-your-phone.md) | Build your phone (drag and drop) | experiment, branch `exp/drag-drop` |

Locked sections: see [LOCKED.md](LOCKED.md).

## Rules every spec keeps
- Wording: “says it can”, “built to”, “asks Android for”. Never “steal”, “spy”, “tracking you”, “detected”, “exposed”.
- Every number recomputes from `data.json`; every claim links to its proof sentence or Exodus report.
- No app picks leave the browser. No analytics.
- Must pass `tests/check_data.py` and `site2/_tests.html` before shipping.
