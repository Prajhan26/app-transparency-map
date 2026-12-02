# ATM-UI-011 · Show old-report gaps as "possible gaps" instead of hiding them
**Status:** shipped

**Why:** 35 of 99 apps have an Exodus report older than a year; 14 of them would show a gap. Hiding them limited the product.
**What:** For those apps, a gap (app asked Android for X; today's policy never mentions X) is shown as a **possible gap**:
- Table: **dashed** blue ring; app name gets "🚩?"; tooltip "Possible gap: the app version from {year} asked Android for this; today's policy never mentions it."
- Cards: amber pill "🚩? possible gap · {year}", headline "Possibly asks Android for N things its policy never mentions", dashed 🚩? tags, tab "🚩? Possible gaps", text ends "A newer app version may differ."
- Gap filter includes them (23 confirmed + 14 possible = 37).
**Unchanged:** the headline number on the opening ("23 of 61") counts only current reports, so the main claim stays watertight.
**Proper fix (data):** refresh the 35 old reports (Exodus re-analysis request, or current app files from a test phone); dashed rings then become solid or disappear.
**Checks:** U33 (confirmed rings only = 44/44), U34/U35 (gap filter = 37).
