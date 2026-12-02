# GLM — Task R1: refresh old Exodus reports

35 apps have an Exodus Privacy report older than one year (list: run
`python3 -c "import json;[print(a['package'],a['built']['report_date']) for a in json.load(open('site2/data.json'))['apps'] if a['built'].get('old_report')]"`).

1. Check whether Exodus Privacy offers a **public** way to request a new analysis of an app (their site / docs / API).
   Read their robots.txt and terms first.
2. If it is public and allowed without an account: submit the 35 package names politely (one per minute, plain User-Agent,
   no personal info). If it needs an account, a captcha, or isn't allowed: **stop and report** — don't work around it.
3. Later (a few hours): re-run `python collect/fetch_exodus.py --force --apps <csv of those 35>` to pick up any new reports.
4. Log in data/STATUS.md: `glm: Task R1 …` with how many were submitted and how many came back newer.
Don't edit anything outside `collect/` and `data/manifest/`.
