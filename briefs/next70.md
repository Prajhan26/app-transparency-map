# Next 70 apps: from 30 to 100

Same rules as README.md and HANDOFF.md §2 (no AstroTalk, no astrology apps, wording rules, no accounts with real data).
New apps go into **staging files** so the live 30 keep working until the 70 are ready.

Pipeline:
1. **Grok:** `data/apps_next70.csv` + 70 policies (Task N1, N2)
2. **GLM:** Exodus reports for the 70 (Task N3)
3. **Claude:** HobbyLM-Embed splits + sorts sentences → `data/proof_sheet_next70.csv`
4. **Grok + Codex:** two independent readers fill the sheet (Task N4 / Codex brief later)
5. **Claude:** merge, rebuild, validate, ship "Now 100 apps"

Everyone logs finished steps in `data/STATUS.md`.

---

## Grok — Task N1: pick the 70 (≈30 min)

Write `data/apps_next70.csv`, same header as `data/apps.csv`:
```
package,name,store_category,policy_url,play_url,notes
```
Start `notes` with `Group: <group>.` using one of the groups below (or an existing one: Dating, Food delivery, Gaming/fantasy, Loans/credit, Payments/UPI, Ride hailing, Shopping, Trading/investing).

Pick widely used apps in India. Suggested list (swap any that don't fit; keep groups balanced; aim for exactly 70):

| Group | Candidates |
|---|---|
| Caller ID / contacts | Truecaller |
| Social / short video | Instagram, Facebook, Snapchat, ShareChat, Moj, Josh, Pinterest |
| Messaging | WhatsApp, Telegram |
| Quick commerce / grocery | Blinkit, Zepto, BigBasket, JioMart |
| Telecom | MyJio, Airtel Thanks, Vi |
| Video / music | JioHotstar, MX Player, Netflix, Prime Video, Spotify, JioSaavn |
| News | Dailyhunt, Inshorts |
| Banking | SBI YONO, HDFC Bank, ICICI iMobile Pay, Kotak811, Axis Mobile |
| Loans / credit (existing group) | Navi, slice, LazyPay, mPokket, Kissht, Bajaj Finserv, TrueBalance |
| Payments / UPI (existing group) | CRED, MobiKwik |
| Trading / investing (existing group) | Dhan, INDmoney, 5paisa, Paytm Money, Kotak Neo |
| Gaming / fantasy (existing group) | MPL, Rummy Circle, WinZO, Junglee Rummy, BGMI, Free Fire MAX |
| Dating / matrimony (use group Dating) | Shaadi.com, BharatMatrimony, Jeevansathi, Hinge, QuackQuack |
| Jobs | Naukri, Apna, Indeed, LinkedIn |
| Travel | IRCTC Rail Connect, MakeMyTrip, redBus, Goibibo, ixigo |
| Health | PharmEasy, Practo, Tata 1mg, Apollo 24/7, HealthifyMe |
| Education | PW, BYJU'S, Unacademy, Duolingo |
| Shopping (existing group) | Ajio, Nykaa, Snapdeal, Tata Neu, Lenskart |

**Leave out:** AstroTalk and every astrology app; government apps (DigiLocker, UMANG, mAadhaar) for now; any app already in `data/apps.csv`.
Log: `grok: Task N1 done, 70 apps in apps_next70.csv`.

## Grok — Task N2: the 70 policies (≈2–3 h)

Exactly as Task B in HANDOFF.md: `data/policies/<package>.txt` + `<package>.meta.json` for each new app.
If one app's privacy policy covers many products (Meta, Google), copy the policy the Play listing links to.
If the policy isn't in English, set `"language": "other"` and move on.
Log every 10: `grok: Task N2 progress, N of 70 policies`. Then `grok: Task N2 done`.

## GLM — Task N3: Exodus reports for the 70 (≈40 min, mostly waiting)

Add an `--apps <csv>` option to `collect/fetch_exodus.py` (default stays `data/apps.csv`), then run:
```
python collect/fetch_exodus.py --apps data/apps_next70.csv
```
Same output (`data/manifest/<package>.json`), same politeness (robots.txt crawl delay 30 s), same rules.
Start as soon as `Task N1 done` appears in STATUS.md. Log: `glm: Task N3 done, N of 70 found`.

## Reading (replaced)

Superseded: see "Task N4" below. The sheet is `data/next70/reading_sheet.csv`; each reader writes its own file.

---

## Grok — Task N2b: the 5 missing policies

Copy by hand (as Task B): Zepto (`com.zeptoconsumerapp`), BigBasket (`com.bigbasket.mobileapp`),
Navi (`com.naviapp`), RummyCircle (`com.games24x7.rummycircle.rummy`), Lenskart (`com.lenskart.app`).
**RummyCircle first.** Log `grok: Task N2b done, N of 5`.

## Grok — Task N4: read the sheet (≈3,045 rows)

Input: `data/next70/reading_sheet.csv`. Each row = one sentence (`sentence`; context in `context`,
judged sentence inside [[...]]) and ONE topic (`data_type`). Same rules as Task H:
YES / NO / NOT_MENTIONED / UNCLEAR, judging that topic only. One sentence can be YES for several
topics (e.g. "we may access your SMS, contacts and camera" is YES for sms, contacts and mic_camera).

Write a NEW file `data/next70/read_grok.csv` with exactly `id,answer`, same rows, same order.
Don't edit the sheet. Don't look at Codex's file. Log `grok: Task N4 done`.

## Grok — Task N4b: read the late sheet (181 rows)

Same as Task N4, for the 4 late policies (RummyCircle, Navi, Lenskart, BigBasket):
input `data/next70/reading_sheet_b.csv`, output a NEW file `data/next70/read_grok_b.csv` (`id,answer`,
same rows, same order). Don't look at Codex's file. Log `grok: Task N4b done`.
(These rows are in a separate sheet on purpose, so the first sheet's row order never changes.)
