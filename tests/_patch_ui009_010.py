"""ATM-UI-009: rings for 'built to' inside each topic cell + filter row.
ATM-UI-010: 'Every app, side by side' — app cards (default) with a Table switch; deep link per app."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()

# ---------- markup ----------
old = s[s.index('  <section id="map">'):s.index('  <section id="built">')]
new = '''  <section id="map">
    <div class="sh"><div class="num">03</div><div><h2>Every app, side by side</h2><p>A dot means the app’s privacy policy says it can take that. A <b class="ring-word">blue ring</b> means the app also asks Android for it. A <b class="ring-word">ring around a dash</b> means it asks Android for something its policy never mentions. Tap any app for the exact sentences.</p></div></div>
    <div class="mbar">
      <div class="seg3" role="tablist" aria-label="Which apps">
        <button data-mode="mine" class="on">My apps</button><button data-mode="all">All apps</button><button data-mode="gaps">🚩 Only apps with a gap</button>
      </div>
      <div class="seg3 view" role="tablist" aria-label="View">
        <button data-view="cards" class="on">Cards</button><button data-view="table">Table</button>
      </div>
    </div>
    <div class="gchips" id="gchips"></div>
    <div class="legend">
      <span><i class="mk yes"></i>Policy says it can</span>
      <span><span class="cell-ring"><i class="mk yes"></i></span>…and the app asks Android for it</span>
      <span><span class="cell-ring gap"><i class="mk nm"></i></span>🚩 Asks Android, policy never mentions it</span>
      <span><i class="mk no"></i>Says it does not</span>
      <span><i class="mk un"></i>Unclear</span>
      <span><i class="mk nm"></i>Not mentioned</span>
      <span><i class="mk nc"></i>Not checked</span>
    </div>
    <div class="cards" id="cards"></div>
    <div class="mapwrap" id="mapwrapT" hidden><table class="map" id="mapt"></table></div>
    <p class="faint" style="font-size:12px;margin-top:12px">🚩 is shown only for apps whose Exodus report is less than a year old. A permission shows what an app is built to do, not what it sends.</p>
  </section>

'''
s = s.replace(old, new, 1)

# ---------- logic ----------
old_js = s[s.index("function renderMap(){"):s.index("function renderStatic(){")]
new_js = r'''let mapMode = "mine", mapView = "cards", mapGroup = null;
const BUILT_T = ["location","contacts","sms","call_logs","installed_apps","photos_files","mic_camera","notifications","device_ids","usage"];
const asks = (a, t) => a.built.status === "ok" && a.built.asks_for.includes(t);
const isGap = (a, t) => GAP_TYPES.includes(t) && asks(a, t) && !a.built.old_report && a.says[t]?.answer === "NOT_MENTIONED";
const gapsOf = a => Object.keys(LBL).filter(t => isGap(a, t));
function cell(a, t){
  const m = mark(a.says[t], t === "installed_apps");
  if (isGap(a, t)) return `<span class="cell-ring gap" title="Asks Android for it; policy never mentions it">${m}</span>`;
  if (asks(a, t)) return `<span class="cell-ring">${m}</span>`;
  return m;
}
function mapApps(){
  let list = mapMode === "mine" ? sel() : apps;
  if (mapMode === "gaps") list = apps.filter(a => gapsOf(a).length);
  if (mapGroup) list = list.filter(a => a.group === mapGroup);
  return list;
}
function renderMap(){
  // filter bar state
  document.querySelectorAll("#map [data-mode]").forEach(b => { b.classList.toggle("on", b.dataset.mode === mapMode);
    b.onclick = () => { mapMode = b.dataset.mode; renderMap(); }; });
  document.querySelectorAll("#map [data-view]").forEach(b => { b.classList.toggle("on", b.dataset.view === mapView);
    b.onclick = () => { mapView = b.dataset.view; renderMap(); }; });
  const base = mapMode === "mine" ? sel() : mapMode === "gaps" ? apps.filter(a => gapsOf(a).length) : apps;
  const gs = groupsOf(base).map(([g, as]) => [g, as.length]);
  $("#gchips").innerHTML = `<button class="gc${mapGroup ? "" : " on"}" data-g="">All groups</button>` + gs.map(([g, n]) => `<button class="gc${mapGroup === g ? " on" : ""}" data-g="${esc(g)}">${esc(g)} <span>${n}</span></button>`).join("");
  document.querySelectorAll("#gchips .gc").forEach(b => b.onclick = () => { mapGroup = b.dataset.g || null; renderMap(); });
  if (mapGroup && !gs.some(([g]) => g === mapGroup)) { mapGroup = null; }
  const s = mapApps(), T = Object.keys(LBL);
  $("#cards").hidden = mapView !== "cards"; $("#mapwrapT").hidden = mapView !== "table";
  renderCards(s);
  if (!s.length){ $("#mapt").innerHTML = '<tbody><tr><td style="padding:28px;text-align:left;color:var(--ink2)">No apps here. Try “All apps”.</td></tr></tbody>'; return; }
  let h = `<thead><tr><th class="app" style="vertical-align:bottom;padding-bottom:12px"><span class="mono">App</span></th>${
    T.map(t => `<th class="${t==="installed_apps"?"acc":""}" scope="col"><span class="rot">${LBL[t]}</span></th>`).join("")
  }<th class="sep" scope="col"><span class="rot">Sees every app</span></th><th scope="col"><span class="rot">Permissions</span></th><th scope="col" class="trk-wrap"><span class="rot" style="margin-left:0">Trackers</span></th></tr></thead><tbody>`;
  for (const [g, as] of groupsOf(s)){
    h += `<tr class="grp"><th colspan="${T.length+4}">${esc(g)}</th></tr>`;
    for (const a of as){
      const b = a.built, ok = b.status === "ok";
      h += `<tr data-p="${esc(a.package)}" tabindex="0" aria-label="${esc(short(a.name))}: open details"><th class="app" scope="row">${esc(short(a.name))}${gapsOf(a).length ? ' <span class="flag">🚩</span>' : ""}</th>${
        T.map(t => `<td class="${t==="installed_apps"?"acc":""}" data-t="${t}">${cell(a, t)}</td>`).join("")
      }<td class="sep" data-b="see">${ok ? (b.can_see_all_apps ? '<i class="mk sq"></i>' : '<i class="mk nm"></i>') : '<i class="mk nc"></i>'}</td>
      <td class="num-cell">${ok ? b.permission_count : "–"}</td>
      <td class="trk-wrap">${ok ? `<span class="trk">${b.trackers.slice(0,28).map(()=>"<i></i>").join("")}</span><span>${b.trackers.length}</span>` : '<span>no report</span>'}</td></tr>`;
    }
  }
  $("#mapt").innerHTML = h + "</tbody>";
  document.querySelectorAll("#mapt tbody tr[data-p]").forEach(tr => {
    tr.onclick = () => openDrawer(tr.dataset.p);
    tr.onkeydown = e => { if (e.key === "Enter" || e.key === " "){ e.preventDefault(); openDrawer(tr.dataset.p); } };
    tr.querySelectorAll("td[data-t]").forEach(td => {
      td.onmousemove = ev => { const a = apps.find(x => x.package === tr.dataset.p), t = td.dataset.t, e = a.says[t];
        const extra = isGap(a, t) ? "<br>🚩 Its app asks Android for this; the policy never mentions it." : asks(a, t) ? "<br>Its app also asks Android for this." : "";
        showTip(ev, `<b>${esc(short(a.name))} · ${LBL[t]}</b><br>${e ? ANS[e.answer] : "Not checked"}${extra}${e?.sentence ? `<span class="s">“${esc(e.sentence.slice(0,180))}${e.sentence.length>180?"…":""}”</span>` : ""}`); };
      td.onmouseleave = hideTip; });
  });
}

// ---------- ATM-UI-010 app cards ----------
const cardTab = {};
function renderCards(list){
  if (mapView !== "cards") { $("#cards").innerHTML = ""; return; }
  if (!list.length) { $("#cards").innerHTML = '<p class="muted">No apps here. Try “All apps”.</p>'; return; }
  const T = Object.keys(LBL);
  $("#cards").innerHTML = list.map(a => {
    const b = a.built, ok = b.status === "ok", g = gapsOf(a), yes = T.filter(t => isYes(a, t)), ask = T.filter(t => asks(a, t));
    const head = g.length ? `Asks Android for <b>${g.length}</b> thing${g.length > 1 ? "s" : ""} its policy never mentions`
      : b.can_see_all_apps ? `Built to see <b>every app</b> on your phone`
      : `Its policy says it can take <b>${yes.length}</b> of 13 kinds of data`;
    const desc = `Its policy says it can take ${yes.length} of 13 kinds of data.` + (ok ? ` Its app asks Android for ${ask.length}${g.length ? `; ${g.length} never mentioned` : ""}.` : " No public Exodus report for its app.");
    const tab = cardTab[a.package] || (g.length ? "gaps" : "say");
    const body = tab === "say" ? (yes.length ? `<ul class="cl">${yes.map(t => `<li><b>${LBL[t]}</b><span>“${esc((a.says[t].sentence || "").slice(0,140))}${(a.says[t].sentence||"").length > 140 ? "…" : ""}”</span></li>`).join("")}</ul>` : '<p class="muted">Nothing on our list.</p>')
      : tab === "built" ? (ok ? `<ul class="cl"><li><b>Sees every app</b><span>${b.can_see_all_apps ? "Yes" : "No"}</span></li><li><b>Asks Android for</b><span>${ask.map(t => LBL[t]).join(", ") || "none of our 13"}</span></li><li><b>Trackers inside</b><span>${b.trackers.length}${b.trackers.length ? ": " + b.trackers.slice(0,6).map(x => esc(x.name)).join(", ") + (b.trackers.length > 6 ? "…" : "") : ""}</span></li></ul>` : '<p class="muted">No public Exodus report for this app.</p>')
      : (g.length ? `<ul class="cl">${g.map(t => `<li><b>🚩 ${LBL[t]}</b><span>The app asks Android for it. The privacy policy never mentions it.</span></li>`).join("")}</ul>` : `<p class="muted">${b.old_report ? "Its Exodus report is over a year old, so we don’t compare." : "No gaps: everything its app asks for, the policy mentions."}</p>`);
    return `<article class="acard" data-p="${esc(a.package)}" id="app-${esc(a.package)}">
      <div class="ac-vis">
        <div class="ac-top">${icon(a)}<span class="mono">${esc(a.group)}</span>${g.length ? '<span class="ac-flag">🚩 gap</span>' : ""}</div>
        <div class="ac-strip">${T.map(t => `<span class="sd" title="${LBL[t]}">${cell(a, t)}</span>`).join("")}</div>
        <div class="ac-head">${head}</div>
      </div>
      <h3 class="ac-title">${esc(short(a.name))}</h3>
      <div class="ac-meta"><span>🛡 ${ok ? `Exodus report ${esc((b.report_date || "").slice(0,7))}` : "No Exodus report"}</span><span>📡 ${ok ? b.trackers.length + " trackers" : "–"}</span>${b.old_report ? '<span class="old">old report</span>' : ""}</div>
      <p class="ac-desc">${desc}</p>
      <div class="ac-tags">${g.map(t => `<span class="tg gap">🚩 ${LBL[t]}</span>`).join("")}${yes.filter(t => !g.includes(t)).slice(0, 6).map(t => `<span class="tg${t === "installed_apps" ? " acc" : ""}">${LBL[t]}</span>`).join("")}${yes.length > 6 ? `<span class="tg more">+${yes.length - 6}</span>` : ""}</div>
      <div class="ac-tabs" role="tablist">${[["say","They say"],["built","Built to do"],["gaps","🚩 Gaps"]].map(([k, l]) => `<button role="tab" aria-selected="${tab === k}" class="${tab === k ? "on" : ""}" data-tab="${k}">${l}</button>`).join("")}</div>
      <div class="ac-body">${body}</div>
      <div class="ac-foot"><button class="ac-open">Open full comparison →</button><button class="ac-copy" title="Copy a link to this app">⧉ Copy link</button></div>
    </article>`; }).join("");
  document.querySelectorAll("#cards .acard").forEach(c => {
    const p = c.dataset.p;
    c.querySelectorAll("[data-tab]").forEach(b => b.onclick = () => { cardTab[p] = b.dataset.tab; renderCards(mapApps()); });
    c.querySelector(".ac-open").onclick = () => openDrawer(p);
    c.querySelector(".ac-copy").onclick = ev => { const url = location.origin + location.pathname + "#app=" + p;
      const done = () => { ev.target.textContent = "✓ Copied"; setTimeout(() => ev.target.textContent = "⧉ Copy link", 1400); };
      (navigator.clipboard ? navigator.clipboard.writeText(url).then(done, () => prompt("Copy this link:", url)) : prompt("Copy this link:", url)); };
  });
}
function openFromHash(){ const m = location.hash.match(/^#app=([\w.]+)/); if (m && apps.some(a => a.package === m[1])) openDrawer(m[1]); }
window.addEventListener("hashchange", openFromHash);

'''
s = s.replace(old_js, new_js, 1)
s = s.replace("  renderPicker(); renderStatic(); renderFacts(); renderAll();", "  renderPicker(); renderStatic(); renderFacts(); renderAll(); openFromHash();", 1)

css = '''
/* ATM-UI-009 rings + filters */
.ring-word{color:var(--accent);font-weight:500}
.cell-ring{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;box-shadow:0 0 0 2px var(--accent);vertical-align:middle}
.cell-ring.gap{box-shadow:0 0 0 2px var(--accent),0 0 0 5px var(--accent-wash);background:var(--accent-wash)}
.legend .cell-ring{width:18px;height:18px}
.flag{font-size:11px}
.mbar{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:12px}
.seg3{display:inline-flex;border:1px solid var(--line);border-radius:999px;padding:3px;background:var(--card);flex-wrap:wrap}
.seg3 button{border:0;background:none;border-radius:999px;padding:8px 14px;font-size:13px}
.seg3 button.on{background:var(--ink);color:var(--paper)}
.gchips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px}
.gc{border:1px solid var(--line);background:none;border-radius:999px;padding:5px 11px;font-size:12px}
.gc span{color:var(--ink3);margin-left:3px} .gc.on{border-color:var(--ink);background:var(--card);font-weight:500}
/* ATM-UI-010 app cards */
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:18px}
.acard{background:#141414;color:#ECEAE5;border-radius:24px;padding:14px 14px 16px;display:flex;flex-direction:column;gap:10px;box-shadow:0 1px 0 rgba(0,0,0,.05)}
.ac-vis{border-radius:16px;padding:16px;background:radial-gradient(120% 90% at 100% 0%,rgba(43,68,255,.38),transparent 60%),radial-gradient(90% 80% at 0% 100%,rgba(198,255,46,.12),transparent 60%),#1d1d1f;min-height:170px;display:flex;flex-direction:column;gap:14px}
.ac-top{display:flex;align-items:center;gap:10px} .ac-top .mono{color:#9E9B94}
.ac-flag{margin-left:auto;font-size:11px;background:rgba(125,141,255,.18);color:#C9D0FF;border-radius:999px;padding:3px 9px}
.ac-strip{display:grid;grid-template-columns:repeat(13,1fr);gap:2px;align-items:center;justify-items:center;--card:#1d1d1f;--ink:#ECEAE5;--ink3:#6E6B66;--line:#333;--accent:#7D8DFF;--accent-wash:rgba(125,141,255,.18)}
.ac-strip .cell-ring{width:18px;height:18px}
.ac-head{font-size:21px;line-height:1.2;letter-spacing:-.015em;margin-top:auto} .ac-head b{color:#9DABFF;font-weight:500}
.ac-title{margin:4px 2px 0;font-size:22px;font-weight:500;letter-spacing:-.01em}
.ac-meta{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12.5px;color:#A7A49E;padding:0 2px}
.ac-meta .old{color:#E2B85C}
.ac-desc{margin:0;font-size:13.5px;line-height:1.45;color:#D9D6D0;padding:0 2px}
.ac-tags{display:flex;flex-wrap:wrap;gap:6px;padding:0 2px}
.tg{font-size:12px;border-radius:6px;padding:3px 8px;background:#2a2a2d;color:#D9D6D0;border:1px solid #38383c}
.tg.acc{background:rgba(125,141,255,.16);border-color:rgba(125,141,255,.45);color:#C9D0FF}
.tg.gap{background:rgba(125,141,255,.22);border-color:#7D8DFF;color:#fff}
.tg.more{color:#9E9B94}
.ac-tabs{display:flex;gap:2px;border-top:1px dashed #38383c;padding-top:10px;margin-top:2px}
.ac-tabs button{background:none;border:0;color:#9E9B94;font-size:13.5px;padding:8px 10px;border-bottom:2px solid transparent}
.ac-tabs button.on{color:#fff;border-bottom-color:#ECEAE5}
.ac-body{min-height:90px;padding:0 2px} .ac-body .muted{color:#9E9B94;font-size:13px}
.cl{list-style:none;margin:0;padding:0;display:grid;gap:8px;max-height:210px;overflow:auto}
.cl li{display:grid;gap:2px;font-size:12.5px} .cl b{font-weight:500;color:#fff} .cl span{color:#B9B6AF}
.ac-foot{display:flex;justify-content:space-between;align-items:center;gap:8px;background:#222225;border-radius:12px;padding:6px 6px 6px 12px;margin-top:auto}
.ac-open{background:none;border:0;color:#ECEAE5;font-size:13px;padding:6px 0;text-align:left}
.ac-copy{background:#2f2f33;border:0;color:#ECEAE5;border-radius:8px;padding:7px 10px;font-size:12px}
.ac-open:hover{color:#9DABFF} .ac-copy:hover{background:#3a3a40}
'''
s = s.replace("</style>", css + "</style>", 1)
p.write_text(s)
print("ATM-UI-009 + 010 applied")
