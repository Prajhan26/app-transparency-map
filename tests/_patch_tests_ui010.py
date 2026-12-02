"""Add page checks U33–U37 for ATM-UI-009/010."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/_tests.html"; h = p.read_text()
add = '''  // ATM-UI-009/010
  const GT=["location","contacts","sms","call_logs","installed_apps","photos_files","mic_camera","notifications","usage"];
  const gapCells=DD0.apps.reduce((n,a)=>n+(a.built.status==="ok"&&!a.built.old_report?GT.filter(t=>a.built.asks_for.includes(t)&&a.says[t]?.answer==="NOT_MENTIONED").length:0),0);
  const gapApps=DD0.apps.filter(a=>a.built.status==="ok"&&!a.built.old_report&&GT.some(t=>a.built.asks_for.includes(t)&&a.says[t]?.answer==="NOT_MENTIONED")).length;
  click($('#map [data-mode="all"]')); await wait(60); click($('#map [data-view="table"]')); await wait(80);
  T("U33. Table rings: every told-vs-built gap cell is marked, and only those", $$("#mapt .cell-ring.gap").length===gapCells, `${$$("#mapt .cell-ring.gap").length} marked / ${gapCells} in data`);
  click($('#map [data-mode="gaps"]')); await wait(80);
  T("U34. Only-gap filter shows exactly the gap apps", $$("#mapt tbody tr[data-p]").length===gapApps, `${$$("#mapt tbody tr[data-p]").length} rows / ${gapApps}`);
  click($('#map [data-view="cards"]')); await wait(80);
  T("U35. Cards view shows one card per app in the filter", $$("#cards .acard").length===gapApps && !$("#cards").hidden, `${$$("#cards .acard").length} cards`);
  click($("#cards .acard").querySelector('[data-tab="built"]')); await wait(60);
  T("U36. Card tabs switch content", $("#cards .acard .ac-tabs .on")?.dataset.tab==="built");
  w.location.hash="#app=com.dream11.fantasy.cricket.football.kabaddi"; await wait(300);
  T("U37. A shared link #app=... opens that app's page", $("#dTitle")?.textContent==="Dream11"); d.dispatchEvent(new w.KeyboardEvent("keydown",{key:"Escape"})); w.location.hash=""; await wait(50);
  click($('#map [data-mode="mine"]')); await wait(60);
'''
anchor = '  click($("#none")); await wait(40); click($("#popular .chip"));'
assert anchor in h
h = h.replace(anchor, add + anchor, 1)
p.write_text(h); print("U33-U37 added")
