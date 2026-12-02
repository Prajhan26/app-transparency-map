"""One-off: switch the opening example from Swiggy to Dream11 (site + tests)."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent

# verify the claim before writing it
pkg = "com.dream11.fantasy.cricket.football.kabaddi"
perms = json.load(open(R / f"data/manifest/{pkg}.json"))["permissions"]
assert any(p.endswith(".CAMERA") for p in perms) and any(p.endswith(".RECORD_AUDIO") for p in perms)
txt = (R / f"data/policies/{pkg}.txt").read_text().lower()
assert not re.search(r"camera|microphone|\bmic\b|audio|voice|video record", txt), "policy mentions it"
d = json.load(open(R / "site2/data.json"))
a = next(x for x in d["apps"] if x["package"] == pkg)
assert a["says"]["mic_camera"]["answer"] == "NOT_MENTIONED" and not a["built"]["old_report"]

p = R / "site2/index.html"; s = p.read_text()
old = s[s.index('  <button class="example"'):s.index('  <div class="kicker mono" style="margin-top:56px">')]
new = f'''  <button class="example" id="example" data-p="{pkg}">
    <span class="mono">For example · Dream11</span>
    <span class="ex-big">A fantasy cricket app asks Android to use your <b>camera</b> and your <b>microphone</b>.</span>
    <span class="ex-small">Dream11’s privacy policy doesn’t mention either. <span class="go">See both side by side →</span></span>
  </button>
'''
s = s.replace(old, new, 1)
s = s.replace('$("#example").onclick = () => openDrawer("in.swiggy.android");', f'$("#example").onclick = () => openDrawer("{pkg}");')
p.write_text(s)

t = R / "site2/_tests.html"; h = t.read_text()
h = h.replace('T("U30. The Swiggy example opens Swiggy\'s page", $("#dTitle")?.textContent==="Swiggy")',
              'T("U30. The example opens Dream11\'s page", $("#dTitle")?.textContent==="Dream11")')
t.write_text(h)

c = R / "tests/check_data.py"; k = c.read_text()
start = k.index("sw = next(a for a in apps"); end = k.index('check("12.')
k = k[:start] + f'''ex = next(a for a in apps if a["package"] == "{pkg}")
exm = json.load(open(R / "data/manifest/{pkg}.json"))["permissions"]
ex_ok = ex["says"].get("mic_camera", {{}}).get("answer") == "NOT_MENTIONED" and not ex["built"]["old_report"] and \\
        all(any(x.endswith(k) for x in exm) for k in (".CAMERA", ".RECORD_AUDIO"))
ex_kw = not re.search(r"camera|microphone|\\bmic\\b|audio|voice|video record", norm(open(R / "data/policies/{pkg}.txt").read()).lower())
check("11. Opening example (Dream11): asks Android for camera + microphone; policy mentions neither (readers + full text)", ex_ok and ex_kw)
''' + k[end:]
c.write_text(k)
print("switched to Dream11")
