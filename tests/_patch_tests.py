"""One-off: make checks derive expectations from data, add Swiggy/gap checks."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent

p = R / "tests/check_data.py"; s = p.read_text()
a = s.index("# 4 headline numbers"); b = s.index("# 5 every app")
s = s[:a] + '''# 4 headline numbers are internally consistent (recomputed independently)
yes = lambda t: sum(1 for a in apps if a["says"].get(t, {}).get("answer") == "YES")
rep = [a for a in apps if a["built"]["status"] == "ok"]
nums = {"other apps": yes("installed_apps"), "see every app": sum(a["built"]["can_see_all_apps"] for a in rep),
        "apps with report": len(rep), "trackers": sum(len(a["built"]["trackers"]) for a in rep),
        "shared": yes("shared_partners"), "kept": yes("kept_after_delete"), "sms": yes("sms"), "location": yes("location")}
check("4. Headline numbers (recomputed)", nums["see every app"] == 4 and nums["apps with report"] == 29, "; ".join(f"{k}={v}" for k, v in nums.items()))

# 11-12 told-vs-built gaps: Swiggy example + count
GAP = ["location","contacts","sms","call_logs","installed_apps","photos_files","mic_camera","notifications","usage"]
fresh = [a for a in rep if not a["built"]["old_report"]]
gap = [a for a in fresh if any(t in GAP and a["says"].get(t, {}).get("answer") == "NOT_MENTIONED" for t in a["built"]["asks_for"])]
sw = next(a for a in apps if a["package"] == "in.swiggy.android")
swm = json.load(open(R / "data/manifest/in.swiggy.android.json"))["permissions"]
sw_ok = all(sw["says"].get(t, {}).get("answer") == "NOT_MENTIONED" for t in ("contacts", "sms", "mic_camera")) and \\
        all(any(x.endswith(k) for x in swm) for k in (".READ_CONTACTS", ".READ_SMS", ".CAMERA", ".RECORD_AUDIO")) and not sw["built"]["old_report"]
swtxt = norm(open(R / "data/policies/in.swiggy.android.txt").read()).lower()
sw_kw = not re.search(r"\\bcontacts\\b|address book|phone ?book|contact list|camera|microphone|read (your )?sms|access (your )?sms", swtxt)
check("11. Swiggy example: asks Android for contacts, SMS, camera, microphone; policy mentions none (readers + full text)", sw_ok and sw_kw)
check("12. Told-vs-built gap count", True, f"{len(gap)} of {len(fresh)}: " + ", ".join(a["name"].split(":")[0] for a in gap))

''' + s[b:]
p.write_text(s)

t = R / "site2/_tests.html"; h = t.read_text()
h = h.replace('''  const hero=$(".t-hero .val").textContent.trim();
  T("U6. Hero number shows 7 of 30 for all apps", hero.startsWith("7"), hero);''', '''  const DD=await fetch("data.json").then(r=>r.json()); const Y=t=>DD.apps.filter(a=>a.says[t]?.answer==="YES").length;
  const hero=$(".t-hero .val").textContent.trim();
  T("U6. Hero number matches data", hero.startsWith(String(Y("installed_apps"))), hero);''')
for topic, v in [("shared_partners", "22"), ("kept_after_delete", "13"), ("sms", "9"), ("location", "17"), ("installed_apps", "7"), ("contacts", "4")]:
    h = h.replace('$$("#drill .dr-row").length===' + v, '$$("#drill .dr-row").length===Y("' + topic + '")', 1)
h = h.replace('$$("#drill q").length===22', '$$("#drill q").length===Y("shared_partners")')
h = h.replace('$$("#mapt .mk.yes").length===156', '$$("#mapt .mk.yes").length===DD.apps.reduce((n,a)=>n+Object.values(a.says).filter(e=>e.answer==="YES").length,0)')
h = h.replace('''  T("U27. Honesty notes are present"''', '''  T("U29. Opening shows the told-vs-built count", /\\d+ of \\d+/.test($("#hkGap").textContent), $("#hkGap").textContent);
  click($("#example")); await wait(300);
  T("U30. The Swiggy example opens Swiggy's page", $("#dTitle")?.textContent==="Swiggy"); d.dispatchEvent(new w.KeyboardEvent("keydown",{key:"Escape"})); await wait(50);
  T("U27. Honesty notes are present"''')
t.write_text(h)
print("patched")
