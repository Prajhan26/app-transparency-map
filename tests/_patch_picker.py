"""One-off: card 2 — search-first picker, popular quick picks, collapsible groups, selected tray."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()

old_html = s[s.index('  <section id="pick">'):s.index('  <section id="numbers">')]
new_html = '''  <section id="pick">
    <div class="sh"><div class="num">01</div><div><h2>Which of these are on your phone?</h2><p>Tap the apps you use. Everything below recounts for your apps. Your picks never leave this page.</p></div></div>
    <div class="finder">
      <input class="search big-search" id="q" type="search" placeholder="Search 30 apps — try “zomato”, “loan”, “dating”" aria-label="Search apps" autocomplete="off">
      <div class="results" id="results" aria-live="polite"></div>
    </div>
    <div class="pop"><span class="mono">Popular in India</span><div class="chips" id="popular"></div></div>
    <div class="tray"><div class="tray-h"><span class="count" id="count"></span>
      <span class="tray-btns"><button class="pill" id="all">Use all apps</button><button class="pill" id="none">Clear</button></span></div>
      <div class="chips" id="tray"></div></div>
    <div class="groups" id="groups"></div>
  </section>

'''
s = s.replace(old_html, new_html, 1)

old_js = s[s.index("function renderPicker(){"):s.index("function renderAll(){")]
new_js = '''const POPULAR = ["com.whatsapp","com.instagram.android","com.phonepe.app","com.google.android.apps.nbu.paisa.user","net.one97.paytm",
  "in.swiggy.android","com.application.zomato","com.flipkart.android","in.amazon.mShop.android.shopping","com.meesho.supply",
  "com.truecaller","com.ubercab","com.olacabs.customer","com.dream11.fantasy.cricket.football.kabaddi","com.nextbillion.groww","com.myntra.android"];
const chip = (a, cls="") => `<button class="chip ${cls}" data-p="${esc(a.package)}" data-other="${isYes(a,"installed_apps")?1:0}" aria-pressed="${picks.has(a.package)}"><span class="dot"></span>${esc(short(a.name))}</button>`;
let openGroups = new Set();
function renderPicker(){
  const q = $("#q").value.toLowerCase().trim();
  $("#q").placeholder = `Search ${apps.length} apps — try “zomato”, “loan”, “dating”`;
  const hits = q ? apps.filter(a => (a.name + " " + a.group + " " + a.package).toLowerCase().includes(q)) : [];
  $("#results").innerHTML = q ? (hits.length ? `<div class="chips">${hits.map(a => chip(a, "res")).join("")}</div>` : '<p class="muted">No app matches. We cover the 30 most-used apps for now; 70 more are coming.</p>') : "";
  $("#popular").innerHTML = POPULAR.map(p => apps.find(a => a.package === p)).filter(Boolean).slice(0, 12).map(a => chip(a, "qp")).join("");
  const sel = apps.filter(a => picks.has(a.package));
  $("#tray").innerHTML = picks.size === apps.length ? '<span class="muted" style="font-size:13px">Showing all apps. Tap “Clear”, then pick yours.</span>'
    : sel.length ? sel.map(a => chip(a, "tr")).join("") : '<span class="muted" style="font-size:13px">Nothing picked yet. Search above or open a group below.</span>';
  $("#groups").innerHTML = groupsOf(apps).map(([g, as]) => { const n = as.filter(a => picks.has(a.package)).length;
    return `<details class="group" data-g="${esc(g)}" ${openGroups.has(g) ? "open" : ""}><summary><span>${esc(g)}</span><span class="mono">${n ? n + " picked · " : ""}${as.length} apps</span></summary><div class="chips">${as.map(a => chip(a)).join("")}</div></details>`; }).join("");
  document.querySelectorAll("#groups details").forEach(d => d.ontoggle = () => { d.open ? openGroups.add(d.dataset.g) : openGroups.delete(d.dataset.g); });
  document.querySelectorAll("#pick .chip").forEach(b => b.onclick = () => {
    const p = b.dataset.p;
    if (picks.size === apps.length) picks = new Set();   // first pick from "all" starts a personal list
    picks.has(p) ? picks.delete(p) : picks.add(p); save(); renderPicker(); renderAll(); });
  $("#count").textContent = picks.size === apps.length ? `All ${apps.length} apps` : `${picks.size} of ${apps.length} apps picked`;
}

'''
s = s.replace(old_js, new_js, 1)
s = s.replace('function renderAll(){ $("#count").textContent = `${picks.size} of ${apps.length} selected`; renderNumbers(); renderMap(); }',
              'function renderAll(){ renderNumbers(); renderMap(); }', 1)
s = s.replace('$("#all").onclick = () => { picks = new Set(apps.map(a => a.package)); save(); renderPicker(); renderAll(); };',
              '$("#all").onclick = () => { picks = new Set(apps.map(a => a.package)); save(); renderPicker(); renderAll(); };', 1)

css = '''
/* picker v2 */
.finder{position:relative}
.big-search{width:100%;font-size:18px;padding:16px 22px;border-radius:14px;border:1px solid var(--ink);background:var(--card)}
.results{margin-top:10px}
.pop{margin-top:22px;display:flex;flex-direction:column;gap:10px}
.tray{margin-top:22px;border-top:1px solid var(--ink);padding-top:14px}
.tray-h{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px}
.tray-h .count{margin:0;font-size:13px;color:var(--ink)}
.tray-btns{display:flex;gap:8px}
#pick .groups{display:block;margin-top:24px;border-top:1px solid var(--line)}
#pick details.group{border-bottom:1px solid var(--line)}
#pick details.group summary{display:flex;justify-content:space-between;align-items:center;padding:14px 2px;cursor:pointer;list-style:none;font-weight:500}
#pick details.group summary::-webkit-details-marker{display:none}
#pick details.group summary::after{content:"+";font-weight:300;font-size:20px;margin-left:12px}
#pick details.group[open] summary::after{content:"–"}
#pick details.group summary .mono{margin-left:auto}
#pick details.group .chips{padding:0 0 16px}
'''
s = s.replace("</style>", css + "</style>", 1)
p.write_text(s)

t = R / "site2/_tests.html"; h = t.read_text()
h = h.replace('$$(".chip").length===30 && !errs.length, `${$$(".chip").length} app chips', '$$("#groups .chip").length===30 && !errs.length, `${$$("#groups .chip").length} app chips')
h = h.replace('$("#count").textContent.startsWith("0 of 30") && $("#grid").textContent.includes("No apps selected")', '$("#count").textContent.startsWith("0 of 30") && $("#grid").textContent.includes("No apps selected")')
h = h.replace('T("U3. Select all picks all 30", $("#count").textContent.startsWith("30 of 30"));', 'T("U3. Use all apps picks all 30", $("#count").textContent.startsWith("All 30"));')
h = h.replace('T("U4. Search filters the app list", $$(".chip").length===1, `${$$(".chip").length} result for "zomato"`);',
              'T("U4. Search shows matching apps", $$("#results .chip").length===1, `${$$("#results .chip").length} result for "zomato"`);')
h = h.replace('''for (const p of ["com.tinder","net.one97.paytm","com.kreditbee.android"]) click($(`.chip[data-p="${p}"]`));''',
              '''for (const p of ["com.tinder","net.one97.paytm","com.kreditbee.android"]) click($(`#groups .chip[data-p="${p}"]`));''')
h = h.replace('  T("U28.', '''  click($("#none")); await wait(40); click($("#popular .chip")); await wait(60);
  T("U31. A popular quick pick adds that app to your picks and the tray", $("#count").textContent.startsWith("1 of 30") && $$("#tray .chip").length===1, $("#count").textContent);
  click($("#all")); await wait(60);
  T("U28.''')
t.write_text(h)
print("picker v2 applied")
