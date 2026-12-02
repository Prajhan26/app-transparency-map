# ATM-UI-022 · Share card: full-bleed dark reference
**Status:** shipped · replaces the framed card of ATM-UI-020 (second reference HTML provided)

Exact values from the reference, scaled ×1080/1024; image height follows the content (≈1080×1600):
- Whole image #080808; photo padding 4, aspect 1016:938, radius 22.
- Content padding 32 / 42 / 66. h1 40px / 400 / −1px, #EDEDED, margin-bottom 18.
- Meta 23px #BEBEBE, gap 23, separator #383838; the reference's own line icons (download tray, history clock) drawn from their SVG paths.
- Description 24px #E0E0E0, line-height 1.38, −0.4px; margins 27 / 34.
- Tags one row: padding 9×11, radius 12, 24px; violet #20152E/#53317E/#A677EC, green #092E28/#127666/#54D5B9, blue #132B36/#2D6178/#69CBEA.
- Tabs: dashed #333 top border, 32 + 32 spacing, 28px #BCBCBC, active #EEE with 2px #737373 underline, spread edge to edge; red card / ● / ○ / □ icons; tabs that don't fit are dropped.
- Command #1C1C1C, radius 17, padding 24×20, 28px #DEDEDE "check yours → {site}", reference copy icon.
- Credit line in the bottom padding: "App Transparency Map · Semantic search by HobbyLM-Embed".
**Content/privacy unchanged:** counts only, zeros dropped, no app names.
**X note:** taller than 4:5, so the timeline shows a crop; the full card opens on tap.
