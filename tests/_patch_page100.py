"""Page checks: derive every count from data.json instead of hard-coding 30 apps."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
t = R / "site2/_tests.html"; h = t.read_text()
rep = [
 ('const click=el=>el&&el.dispatchEvent(new w.MouseEvent("click",{bubbles:true}));',
  'const click=el=>el&&el.dispatchEvent(new w.MouseEvent("click",{bubbles:true}));\n  const DD0=await fetch("data.json").then(r=>r.json()); const N=DD0.apps.length;'),
 ('$$("#groups .chip").length===30 && !errs.length', '$$("#groups .chip").length===N && !errs.length'),
 ('$("#count").textContent.startsWith("0 of 30")', '$("#count").textContent.startsWith("0 of "+N)'),
 ('T("U3. Use all apps picks all 30", $("#count").textContent.startsWith("All 30"));', 'T("U3. Use all apps picks all", $("#count").textContent.startsWith("All "+N));'),
 ('$("#count").textContent.startsWith("1 of 30")', '$("#count").textContent.startsWith("1 of "+N)'),
 ('T("U5. Picks are remembered on this device only (local storage)", Array.isArray(stored)&&stored.length===30);', 'T("U5. Picks are remembered on this device only (local storage)", Array.isArray(stored)&&stored.length===N);'),
]
for a, b in rep:
    assert a in h, a[:60]; h = h.replace(a, b, 1)
# trackers + see-all + map rows from data
old14 = h[h.index('  await drill("trackers");'):h.index('  await drill("seeall");')]
new14 = '''  await drill("trackers"); const top=$("#drill .dr-row b")?.textContent;
  const rep2=DD0.apps.filter(a=>a.built.status==="ok").sort((a,b)=>b.built.trackers.length-a.built.trackers.length);
  T("U14. 'Trackers inside' ranks every app with a report, most trackers first, all named", $$("#drill .dr-row").length===rep2.length && $$("#drill .dr-row")[0].querySelectorAll(".dr-chips span").length===rep2[0].built.trackers.length, `first: ${top} (${rep2[0].built.trackers.length})`);
'''
h = h.replace(old14, new14, 1)
h = h.replace('T("U15. \'See every app\' shows 4 cards", $$("#drill .seer").length===4);',
              'T("U15. \'See every app\' shows one card per app built for it", $$("#drill .seer").length===DD0.apps.filter(a=>a.built.can_see_all_apps).length, `${$$("#drill .seer").length} cards`);')
h = h.replace('T("U18. Map has 30 app rows x 13 topics", rows.length===30 &&', 'T("U18. Map has one row per app x 13 topics", rows.length===N &&')
h = h.replace('$$("#mapt .mk.sq").length===4', '$$("#mapt .mk.sq").length===DD0.apps.filter(a=>a.built.can_see_all_apps).length')
t.write_text(h); print("page checks now data-driven")
