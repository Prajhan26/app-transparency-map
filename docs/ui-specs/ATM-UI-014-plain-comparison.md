# ATM-UI-014 · Section 03 in plain words (no symbol legend)
**Status:** shipped · **Replaces** the dot/ring grid of ATM-UI-009 (rings were confusing as an end CTA)

**Intro:** "For each app: what it **told you** it can take, what its app **asks your phone** for, and **🚩 what it asks for but never told you**. Tap any app for the exact sentences."
**Table (Table view):** one row per app, words instead of symbols. Columns: App · **🚩 Asks for, but never told you** (solid blue chips; older app versions as dashed chips "SMS · 2024 app") · They told you they can take (chips + count) · Their app asks your phone for (chips + count; "Every app on your phone" chip in blue). Apps with 🚩 sorted first.
**Cards:** the 13-dot strip is replaced by three plain numbers: Told you · Asks your phone for · 🚩 Never told you. Tabs renamed: Told you · Asks your phone · 🚩 Never told you.
**Removed:** the 7-symbol legend.
**Checks:** U18 (3 columns per row), U19 (told chips = all YES answers), U33 (🚩 chips = 44 gap cells), U39 (🚩 column second).
