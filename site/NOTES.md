# Site v0 notes

Built a static, mobile-first app picker, policy totals, app-file totals, filterable comparison, per-app proof details, optional launch-test column, shareable PNG, and method section. It loads `results.json` first and falls back to the invented mock with a prominent demo banner. Picks stay in local storage; there is no analytics.

The contract does not provide links to app-file evidence, individual launch-test sources, or peer-level evidence. The site points counts to the available dated records rather than inventing source links. The report email is a placeholder, as requested. Mismatches are deliberately not displayed on day one, including publishable ones, to avoid named contrasts before the legal process. The comparison uses a data-type selector rather than a horizontally scrolling table for mobile. The launch-test wording assumes the supplied counts describe known ad/tracking servers. Replace the mock and placeholder before publication.

The requested status-log update was not made because `data/` is outside the explicitly permitted `site/` workspace.

## Real data update

The site now reads the real results file and displays its preview warning verbatim. Headline totals, Exodus report details, missing reports, embedding proof and the supplied review method use the current fields. No fallback network request is made; selections remain local. The preview warning notes that the data is not ready to publish.
