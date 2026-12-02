# ATM-UI-010 · App cards ("Every app, side by side", default view)
**Status:** shipped · **Inspired by:** dark model card reference (image, title, meta, description, coloured tags, tabs, command bar with copy)

**Card anatomy:**
- **Visual panel:** app icon (initials, colour from package), group, "🚩 gap" pill; the app's 13 marks in one strip (with rings); one big line: "Asks Android for N things its policy never mentions" / "Built to see every app on your phone" / "Its policy says it can take N of 13 kinds of data".
- **Title:** app name. **Meta:** 🛡 Exodus report YYYY-MM · 📡 N trackers · "old report" if > 1 year.
- **Description:** "Its policy says it can take X of 13 kinds of data. Its app asks Android for Y; Z never mentioned."
- **Tags:** 🚩 gap topics first, then what the policy says it can take (other apps in blue), "+n".
- **Tabs:** They say (topic + quote) · Built to do (sees every app, asks Android for, trackers) · 🚩 Gaps. Default tab = Gaps if any, else They say.
- **Action bar:** "Open full comparison →" (app page) · "⧉ Copy link" → `…#app=<package>`; opening that link opens the app's page (shareable per app).
**Checks:** U35 (one card per filtered app), U36 (tabs), U37 (shared link opens the app).
