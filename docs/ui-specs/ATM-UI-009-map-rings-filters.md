# ATM-UI-009 · Map: "built to" rings inside each cell + filters
**Status:** shipped

**What:** In every topic cell, the policy mark (dot / ring / half / dash) now sits inside a **blue ring** when the app's Android package asks for that thing. A **ring around a dash** (filled with a blue wash) = 🚩 the app asks Android for it and the policy never mentions it. App names with any gap get 🚩.
**Rule for 🚩:** Exodus report < 1 year old, topic is one of location, contacts, SMS, call history, other apps, photos & files, mic & camera, notifications, usage (not device IDs), and both readers + full text say "not mentioned". Same rule as the opening count.
**Filters:** My apps · All apps · 🚩 Only apps with a gap — plus group chips with counts. View switch: Cards · Table.
**Copy:** title "Every app, side by side"; line explains dot / blue ring / ring around a dash; footnote "🚩 only for Exodus reports < 1 year old; a permission shows what an app is built to do, not what it sends."
**Checks:** U33 (rings = gap cells in data, 44/44), U34 (gap filter = gap apps).
