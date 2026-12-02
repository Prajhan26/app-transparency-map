"""ATM-UI-011: show old-report gaps as 'possible gaps' (dashed ring + year) instead of hiding them."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()

def rep(a, b):
    global s
    assert a in s, a[:70]; s = s.replace(a, b, 1)

rep('const gapsOf = a => Object.keys(LBL).filter(t => isGap(a, t));',
    '''const gapsOf = a => Object.keys(LBL).filter(t => isGap(a, t));
const isOldGap = (a, t) => GAP_TYPES.includes(t) && asks(a, t) && a.built.old_report && a.says[t]?.answer === "NOT_MENTIONED";
const oldGapsOf = a => Object.keys(LBL).filter(t => isOldGap(a, t));
const yr = a => (a.built.report_date || "").slice(0, 4);''')
rep('''  if (isGap(a, t)) return `<span class="cell-ring gap" title="Asks Android for it; policy never mentions it">${m}</span>`;''',
    '''  if (isGap(a, t)) return `<span class="cell-ring gap" title="Asks Android for it; policy never mentions it">${m}</span>`;
  if (isOldGap(a, t)) return `<span class="cell-ring gap old" title="Possible gap: based on the app version from ${yr(a)}">${m}</span>`;''')
rep('  if (mapMode === "gaps") list = apps.filter(a => gapsOf(a).length);',
    '  if (mapMode === "gaps") list = apps.filter(a => gapsOf(a).length || oldGapsOf(a).length);')
rep('const base = mapMode === "mine" ? sel() : mapMode === "gaps" ? apps.filter(a => gapsOf(a).length) : apps;',
    'const base = mapMode === "mine" ? sel() : mapMode === "gaps" ? apps.filter(a => gapsOf(a).length || oldGapsOf(a).length) : apps;')
rep('''${gapsOf(a).length ? ' <span class="flag">🚩</span>' : ""}</th>''',
    '''${gapsOf(a).length ? ' <span class="flag">🚩</span>' : oldGapsOf(a).length ? ` <span class="flag old" title="Possible gap, app version from ${yr(a)}">🚩?</span>` : ""}</th>''')
rep('''        const extra = isGap(a, t) ? "<br>🚩 Its app asks Android for this; the policy never mentions it." : asks(a, t) ? "<br>Its app also asks Android for this." : "";''',
    '''        const extra = isGap(a, t) ? "<br>🚩 Its app asks Android for this; the policy never mentions it." : isOldGap(a, t) ? `<br>🚩? Possible gap: the app version from ${yr(a)} asked Android for this; today’s policy never mentions it.` : asks(a, t) ? "<br>Its app also asks Android for this." : "";''')

# cards
rep('''    const b = a.built, ok = b.status === "ok", g = gapsOf(a), yes = T.filter(t => isYes(a, t)), ask = T.filter(t => asks(a, t));''',
    '''    const b = a.built, ok = b.status === "ok", g = gapsOf(a), og = oldGapsOf(a), yes = T.filter(t => isYes(a, t)), ask = T.filter(t => asks(a, t));''')
rep('''      : b.can_see_all_apps ? `Built to see <b>every app</b> on your phone`''',
    '''      : og.length ? `Possibly asks Android for <b>${og.length}</b> thing${og.length > 1 ? "s" : ""} its policy never mentions`
      : b.can_see_all_apps ? `Built to see <b>every app</b> on your phone`''')
rep('''(ok ? ` Its app asks Android for ${ask.length}${g.length ? `; ${g.length} never mentioned` : ""}.` : " No public Exodus report for its app.")''',
    '''(ok ? ` Its app ${b.old_report ? `(version from ${yr(a)}) ` : ""}asks Android for ${ask.length}${g.length ? `; ${g.length} never mentioned` : og.length ? `; ${og.length} never mentioned` : ""}.` : " No public Exodus report for its app.")''')
rep('''    const tab = cardTab[a.package] || (g.length ? "gaps" : "say");''',
    '''    const tab = cardTab[a.package] || (g.length || og.length ? "gaps" : "say");''')
rep('''      : (g.length ? `<ul class="cl">${g.map(t => `<li><b>🚩 ${LBL[t]}</b><span>The app asks Android for it. The privacy policy never mentions it.</span></li>`).join("")}</ul>` : `<p class="muted">${b.old_report ? "Its Exodus report is over a year old, so we don’t compare." : "No gaps: everything its app asks for, the policy mentions."}</p>`);''',
    '''      : (g.length ? `<ul class="cl">${g.map(t => `<li><b>🚩 ${LBL[t]}</b><span>The app asks Android for it. The privacy policy never mentions it.</span></li>`).join("")}</ul>`
        : og.length ? `<ul class="cl">${og.map(t => `<li><b>🚩? ${LBL[t]}</b><span>Possible gap: the app version from ${yr(a)} asked Android for it, and today’s privacy policy never mentions it. A newer app version may differ.</span></li>`).join("")}</ul>`
        : `<p class="muted">${b.old_report ? `No gaps in the app version from ${yr(a)}.` : "No gaps: everything its app asks for, the policy mentions."}</p>`);''')
rep('''<span class="mono">${esc(a.group)}</span>${g.length ? '<span class="ac-flag">🚩 gap</span>' : ""}</div>''',
    '''<span class="mono">${esc(a.group)}</span>${g.length ? '<span class="ac-flag">🚩 gap</span>' : og.length ? `<span class="ac-flag old">🚩? possible gap · ${yr(a)}</span>` : ""}</div>''')
rep('''      <div class="ac-tags">${g.map(t => `<span class="tg gap">🚩 ${LBL[t]}</span>`).join("")}${yes.filter(t => !g.includes(t))''',
    '''      <div class="ac-tags">${g.map(t => `<span class="tg gap">🚩 ${LBL[t]}</span>`).join("")}${og.map(t => `<span class="tg gap old">🚩? ${LBL[t]}</span>`).join("")}${yes.filter(t => !g.includes(t))''')
rep('[["say","They say"],["built","Built to do"],["gaps","🚩 Gaps"]]', '[["say","They say"],["built","Built to do"],["gaps", og.length && !g.length ? "🚩? Possible gaps" : "🚩 Gaps"]]')

# legend + footnote
rep('''      <span><span class="cell-ring gap"><i class="mk nm"></i></span>🚩 Asks Android, policy never mentions it</span>''',
    '''      <span><span class="cell-ring gap"><i class="mk nm"></i></span>🚩 Asks Android, policy never mentions it</span>
      <span><span class="cell-ring gap old"><i class="mk nm"></i></span>🚩? Same, but from an app version over a year old</span>''')
rep('🚩 is shown only for apps whose Exodus report is less than a year old. A permission shows what an app is built to do, not what it sends.',
    '🚩 uses app versions from the last year. 🚩? marks a possible gap from an older app version (the year is shown); a newer version may differ. A permission shows what an app is built to do, not what it sends.')

css = '''
/* ATM-UI-011 possible (old-report) gaps */
.cell-ring.gap.old{box-shadow:none;background:transparent;outline:2px dashed var(--accent);outline-offset:-2px}
.flag.old{opacity:.75}
.ac-flag.old{background:rgba(226,184,92,.16);color:#F0D49A}
.tg.gap.old{background:transparent;border-style:dashed;border-color:#7D8DFF}
'''
s = s.replace("</style>", css + "</style>", 1)
p.write_text(s)

t = R / "site2/_tests.html"; h = t.read_text()
h = h.replace('$$("#mapt .cell-ring.gap").length===gapCells', '$$("#mapt .cell-ring.gap:not(.old)").length===gapCells')
h = h.replace('`${$$("#mapt .cell-ring.gap").length} marked / ${gapCells} in data`', '`${$$("#mapt .cell-ring.gap:not(.old)").length} marked / ${gapCells} in data`')
h = h.replace('''const gapApps=DD0.apps.filter(a=>a.built.status==="ok"&&!a.built.old_report&&GT.some(t=>a.built.asks_for.includes(t)&&a.says[t]?.answer==="NOT_MENTIONED")).length;''',
              '''const gapApps=DD0.apps.filter(a=>a.built.status==="ok"&&GT.some(t=>a.built.asks_for.includes(t)&&a.says[t]?.answer==="NOT_MENTIONED")).length;''')
h = h.replace('T("U34. Only-gap filter shows exactly the gap apps"', 'T("U34. Gap filter shows exactly the gap + possible-gap apps"')
t.write_text(h)
print("ATM-UI-011 applied")
