"""ATM-UI-014: section 03 in plain words — 3-column comparison table, simple card header, no symbol legend."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()
def rep(a, b):
    global s
    assert a in s, a[:80]; s = s.replace(a, b, 1)

# intro + legend
a0 = s.index('    <div class="sh"><div class="num">03</div>'); a1 = s.index('    <div class="mbar">')
s = s[:a0] + '''    <div class="sh"><div class="num">03</div><div><h2>Every app, side by side</h2><p>For each app: what it <b>told you</b> it can take, what its app <b>asks your phone</b> for, and <b class="ring-word">🚩 what it asks for but never told you</b>. Tap any app for the exact sentences.</p></div></div>
''' + s[a1:]
l0 = s.index('    <div class="legend">', s.index('<section id="map">')); l1 = s.index('    <div class="cards" id="cards"></div>')
s = s[:l0] + s[l1:]
rep('🚩 uses app versions from the last year. 🚩? marks a possible gap from an older app version (the year is shown); a newer version may differ. A permission shows what an app is built to do, not what it sends.',
    '🚩 compares today’s privacy policy with the app version from the last year. When we only have an older app version, the chip shows its year (for example “SMS · 2024 app”); a newer version may differ. “Asks your phone for” means the app is built to request it, not that it sends anything.')

# table -> compare list
t0 = s.index('  if (!s.length){ $("#mapt").innerHTML'); t1 = s.index('// ---------- ATM-UI-010 app cards ----------')
s = s[:t0] + r'''  if (!s.length){ $("#mapt").innerHTML = '<tbody><tr><td style="padding:28px;text-align:left;color:var(--ink2)">No apps here. Try “All apps”.</td></tr></tbody>'; return; }
  const T = Object.keys(LBL);
  const rows = [...s].sort((x, y) => (gapsOf(y).length * 10 + oldGapsOf(y).length) - (gapsOf(x).length * 10 + oldGapsOf(x).length) || short(x.name).localeCompare(short(y.name)));
  const chips = (ts, cls = "") => ts.length ? ts.map(t => `<span class="cchip ${cls}">${LBL[t]}</span>`).join("") : '<span class="none">—</span>';
  let h = `<thead><tr><th class="c-app">App</th><th>They told you they can take</th><th>Their app asks your phone for</th><th class="c-gap">🚩 Asks for, but never told you</th></tr></thead><tbody>`;
  for (const a of rows){
    const b = a.built, ok = b.status === "ok", g = gapsOf(a), og = oldGapsOf(a);
    const told = T.filter(t => isYes(a, t)), ask = T.filter(t => asks(a, t));
    h += `<tr data-p="${esc(a.package)}" tabindex="0" aria-label="${esc(short(a.name))}: open details">
      <th class="c-app" scope="row"><b>${esc(short(a.name))}</b><span class="mono">${esc(a.group)}</span></th>
      <td class="c-told"><span class="cnum">${told.length}</span>${chips(told)}</td>
      <td class="c-ask">${ok ? `<span class="cnum">${ask.length}</span>${chips(ask)}${b.can_see_all_apps ? '<span class="cchip see">Every app on your phone</span>' : ""}` : '<span class="none">No public report for its app</span>'}</td>
      <td class="c-gap">${g.length || og.length ? g.map(t => `<span class="cchip gapchip">${LBL[t]}</span>`).join("") + og.map(t => `<span class="cchip gapchip old">${LBL[t]} · ${yr(a)} app</span>`).join("") : '<span class="none">None</span>'}</td></tr>`;
  }
  $("#mapt").innerHTML = h + "</tbody>";
  document.querySelectorAll("#mapt tbody tr[data-p]").forEach(tr => {
    tr.onclick = () => openDrawer(tr.dataset.p);
    tr.onkeydown = e => { if (e.key === "Enter" || e.key === " "){ e.preventDefault(); openDrawer(tr.dataset.p); } };
  });
}

''' + s[t1:]

# cards: replace dot strip with three plain numbers
rep('''        <div class="ac-strip">${T.map(t => `<span class="sd" title="${LBL[t]}">${cell(a, t)}</span>`).join("")}</div>''',
    '''        <div class="ac-nums"><span><b>${yes.length}</b>Told you</span><span><b>${ok ? ask.length : "–"}</b>Asks your phone for</span><span class="${g.length || og.length ? "hot" : ""}"><b>${g.length + og.length}</b>🚩 Never told you</span></div>''')
rep('''        : og.length ? `<ul class="cl">${og.map(t => `<li><b>🚩? ${LBL[t]}</b>''', '''        : og.length ? `<ul class="cl">${og.map(t => `<li><b>🚩 ${LBL[t]} · ${yr(a)} app</b>''')
rep('''${og.map(t => `<span class="tg gap old">🚩? ${LBL[t]}</span>`).join("")}''', '''${og.map(t => `<span class="tg gap old">🚩 ${LBL[t]} · ${yr(a)} app</span>`).join("")}''')
rep('[["say","They say"],["built","Built to do"],["gaps", og.length && !g.length ? "🚩? Possible gaps" : "🚩 Gaps"]]', '[["say","Told you"],["built","Asks your phone"],["gaps","🚩 Never told you"]]')
rep('''`<span class="ac-flag old">🚩? possible gap · ${yr(a)}</span>`''', '''`<span class="ac-flag old">🚩 from ${yr(a)} app</span>`''')

css = '''
/* ATM-UI-014 plain comparison */
.map.cmp{min-width:860px;border-collapse:collapse}
.map.cmp thead th{height:auto;vertical-align:bottom;text-align:left;padding:14px 14px 10px;font-size:12px;font-weight:500;color:var(--ink2);border-bottom:1px solid var(--line)}
.map.cmp thead th.c-gap{color:var(--accent)}
.map.cmp td,.map.cmp th.c-app{height:auto;width:auto;text-align:left;vertical-align:top;padding:12px 14px;border-bottom:1px solid var(--line2)}
.map.cmp th.c-app{position:sticky;left:0;background:var(--card);width:190px;font-weight:400}
.map.cmp th.c-app b{display:block;font-weight:500;font-size:14px} .map.cmp th.c-app .mono{font-size:10px}
.map.cmp td.c-gap{background:var(--accent-wash);min-width:200px}
.cnum{display:inline-block;min-width:22px;font-family:var(--mono);font-size:11px;color:var(--ink3);margin-right:4px}
.cchip{display:inline-block;font-size:12px;border:1px solid var(--line);border-radius:6px;padding:2px 7px;margin:2px 4px 2px 0;background:var(--paper)}
.cchip.see{border-color:var(--accent);color:var(--accent);font-weight:500}
.cchip.gapchip{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:500}
.cchip.gapchip.old{background:transparent;color:var(--accent);border-style:dashed}
.none{color:var(--ink3);font-size:12px}
.ac-nums{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.ac-nums span{display:flex;flex-direction:column;gap:2px;font-size:11.5px;color:#A7A49E;background:rgba(255,255,255,.04);border-radius:10px;padding:8px 10px}
.ac-nums b{font-size:26px;font-weight:400;color:#ECEAE5;letter-spacing:-.02em;line-height:1}
.ac-nums span.hot{background:rgba(125,141,255,.2);color:#DCE1FF} .ac-nums span.hot b{color:#fff}
'''
s = s.replace("</style>", css + "</style>", 1)
rep('<table class="map" id="mapt">', '<table class="map cmp" id="mapt">')
p.write_text(s)

# tests
t = R / "site2/_tests.html"; h = t.read_text()
def trep(a, b):
    global h
    assert a in h, a[:70]; h = h.replace(a, b, 1)
trep('''  T("U18. Map has one row per app x 13 topics", rows.length===N && rows.every(r=>r.querySelectorAll("td[data-t]").length===13));''',
     '''  T("U18. Comparison has one row per app, 3 columns each", rows.length===N && rows.every(r=>r.querySelectorAll("td").length===3));''')
trep('''$$("#mapt .mk.yes").length===DD.apps.reduce((n,a)=>n+Object.values(a.says).filter(e=>e.answer==="YES").length,0)''',
     '''$$("#mapt td.c-told .cchip").length===DD.apps.reduce((n,a)=>n+Object.values(a.says).filter(e=>e.answer==="YES").length,0)''')
trep('''$$("#mapt .mk.sq").length===DD0.apps.filter(a=>a.built.can_see_all_apps).length''', '''$$("#mapt .cchip.see").length===DD0.apps.filter(a=>a.built.can_see_all_apps).length''')
trep('''`${$$("#mapt .mk.yes").length} yes, ${$$("#mapt .mk.sq").length} see-all`''', '''`${$$("#mapt td.c-told .cchip").length} told, ${$$("#mapt .cchip.see").length} see-all`''')
t0 = h.index('  const td=rows[0].querySelector('); t1 = h.index('  click(rows[0]); await wait(350);')
h = h[:t0] + h[t1:]
trep('$$("#mapt .cell-ring.gap:not(.old)").length===gapCells', '$$("#mapt .gapchip:not(.old)").length===gapCells')
trep('`${$$("#mapt .cell-ring.gap:not(.old)").length} marked / ${gapCells} in data`', '`${$$("#mapt .gapchip:not(.old)").length} marked / ${gapCells} in data`')
trep('T("U33. Table rings: every told-vs-built gap cell is marked, and only those"', 'T("U33. Every told-vs-built gap appears as a 🚩 chip, and only those"')
t.write_text(h)
print("ATM-UI-014 applied")
