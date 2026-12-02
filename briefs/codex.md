# Brief for Codex: build the website

Project: `/Users/prajhan/refuel/app-transparency-map`. Read `README.md` (rules) and
`CONTRACTS.md` section 8 first. **Work only inside `site/`.**

## What you're building

A static, mobile-first page (plain HTML/CSS/JS, no build step, no backend) that reads
`results.json` and shows people what their apps **say** they can collect and what
the apps are **built to do**. Develop against `site/mock/results.json` (fake data).
The real file will land at `site/results.json` with the same shape; load that first
and fall back to the mock, showing a visible "DEMO DATA" banner when using the mock.

## Screens

1. **Pick your apps.** Search box + grid of app tiles (name, group). Multi-select. "Select all" for browsing.
2. **Your totals (the main moment).** Big numbers, one row per data type, counting only the picked apps:
   "**12** of your 15 apps say they can collect your location". Counts use `says[type].answer == "YES"`.
   Under the totals, a second block: "**6** of your apps are built to check which other apps you have"
   (from `built.checks_for_apps.total > 0`) and "**9** ask Android for your location" (from `built.asks_for`).
3. **Grid.** Picked apps (rows) × data types (columns). Each cell shows two small marks: *says* (YES / NO / not mentioned / unclear / not checked) and *built* (asks for it or not). Tap a cell → proof.
4. **App detail.** Two columns: **They say** | **Built to do**.
   - They say: per data type, answer + the policy sentence + policy link + "copied on" date.
   - Built to do: permissions it asks for, "checks for N other apps" with a category breakdown bar
     (Dating 41, Trading 64…), relatedness label, trackers list.
   - **Odd one out:** when `answer == "YES"` and `peers_yes / peers_total <= 0.2`, show
     "Only {peers_yes} of {peers_total} similar apps say this."
   - Relatedness copy: expected = "Mostly apps related to what it does", mixed = "A mix of related and unrelated apps",
     unexpected = "Mostly apps unrelated to what it does", none = "Doesn't list other apps".
5. **Share card.** Canvas-drawn PNG of the visitor's totals (no app names, just counts) + site URL.
   Use the Web Share API on phones, download on desktop.
6. **How this works** page: plain-language method, limits, dates, models used, "report an error" mailto link (placeholder address).

## Hard rules

- **Never render a mismatch whose `publish` is `false`.** (Write the renderer for mismatches, but filter them out.)
- Copy uses only: "say they can", "their policy says", "built to check", "asks Android for". Never "steal", "spy", "tracking you", "detected".
- A missing `says[type]` means **not checked yet**: render differently from `NOT_MENTIONED`, and don't count it.
- `NOT_MENTIONED` copy: "Policy doesn't mention it. That doesn't mean they don't collect it."
- Picked apps stay in the browser. No network calls except loading `results.json`. No analytics code.
  Remember picks in `localStorage` (wrapped in try/catch).
- Mobile first: 390px wide must work with no sideways scroll. Most visitors come from WhatsApp/X on phones.
- Dark mode via `prefers-color-scheme`. Accessible contrast. Proof links open in a new tab.
- No external scripts or fonts required.

## Done when

- Works opening `site/index.html` from a local static server (`python3 -m http.server` in `site/`).
- All 16 fake apps render; picking 0 apps shows an empty state; the "failed" and "thin" policy statuses render sensibly.
- A short `site/NOTES.md` lists what you built and anything you were unsure about.
