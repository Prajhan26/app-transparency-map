"""Card 3: hero 'Your other apps' shows say + built together; new 'Told you vs built' tile + drill."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()

old_hero = s[s.index('  T("t:installed_apps","t-hero",'):s.index('  `<div class="tile t-bars">')]
new_hero = '''  `<div class="tile t-hero hero2">
    <div class="lab">Your other apps</div>
    <div class="h2row">
      <button class="h2c drillable${drillKey==="t:installed_apps"?" on":""}" data-drill="t:installed_apps">
        <span class="val acc">${other.length}<small>of ${n}</small></span>
        <span class="cap">of your apps <b>say</b> in their privacy policy they can collect information about other apps on your phone.</span>
        <span class="more">Show apps ↓</span></button>
      <button class="h2c drillable${drillKey==="seeall"?" on":""}" data-drill="seeall">
        <span class="val acc">${seeAll.length}<small>of ${withRep.length}</small></span>
        <span class="cap">are <b>built</b> to ask Android for a list of every app on your phone.</span>
        <span class="more">See what they can see ↓</span></button>
    </div>
    ${(() => { const b = seeAll.filter(a => /bank/i.test(a.group)); const t = seeAll.filter(a => /telecom/i.test(a.group));
      const x = b.length ? `Your bank app${b.length > 1 ? "s" : ""} (${b.map(a => esc(short(a.name))).join(", ")}) ${b.length > 1 ? "are" : "is"} one of them.` :
                t.length ? `Your telecom app (${t.map(a => esc(short(a.name))).join(", ")}) is one of them.` : "";
      return x ? `<div class="h2note">${x}</div>` : ""; })()}
  </div>` +
'''
s = s.replace(old_hero, new_hero, 1)

old_see = s[s.index('  T("seeall","",'):s.index('  T("trackers","",')]
new_see = '''  (() => { const g = gapApps(), mine = g.gap.filter(a => picks.size === 0 || picks.has(a.package)), base = g.fresh.filter(a => picks.size === 0 || picks.has(a.package));
    return T("gaps","",`<div class="lab">Told you vs built ${open}</div><div class="val">${mine.length}<small>of ${base.length}</small></div>
    <div class="cap">of your apps ask Android for something their own privacy policy never mentions.</div>`); })() +
'''
s = s.replace(old_see, new_see, 1)

# drill for gaps
hook = '''  } else if (drillKey === "seeall"){'''
add = '''  } else if (drillKey === "gaps"){
    const g = gapApps(); const list = g.gap.filter(a => picks.size === 0 || picks.has(a.package));
    const gt = a => a.built.asks_for.filter(t => GAP_TYPES.includes(t) && a.says[t]?.answer === "NOT_MENTIONED");
    html = head(`${list.length} of your apps ask Android for things their policy never mentions`, "What they told you vs what they built") +
      (list.length ? `<div class="dr-list">${list.map(a => `<button class="dr-row" data-p="${esc(a.package)}">
        <span class="dr-app"><b>${esc(short(a.name))}</b><span class="mono">${esc(a.group)}</span></span>
        <span><span class="mono">App asks Android for</span><br>${gt(a).map(t => `<b class="gap-t">${LBL[t]}</b>`).join(" ")}<br><span class="muted" style="font-size:13px">Its privacy policy doesn’t mention ${gt(a).length > 1 ? "any of these" : "it"}.</span></span>
        <span class="dr-go">Compare →</span></button>`).join("")}</div>
        <p class="faint dr-foot">Compared only for apps whose Exodus report is less than a year old. Both readers checked the full policy text. Asking for a permission shows what an app is built to do, not what it sends.</p>`
      : '<p class="muted">None of the apps you picked.</p>');
'''
assert hook in s; s = s.replace(hook, add + hook, 1)

css = '''
.hero2 .h2row{display:grid;grid-template-columns:1fr 1fr;gap:0;margin-top:4px}
.h2c{display:flex;flex-direction:column;gap:8px;text-align:left;background:none;border:0;padding:6px 14px 10px 0;font:inherit;color:inherit;cursor:pointer;border-radius:8px}
.h2c + .h2c{padding-left:18px;border-left:1px solid var(--line)}
.hero2 .val{font-size:clamp(64px,7vw,104px)}
.h2c .cap{margin-top:0;color:var(--ink)} .h2c .cap b{font-weight:600}
.h2c .more{float:none;margin-top:auto}
.h2c.on{background:var(--ink);color:var(--paper);padding-left:14px} .h2c.on .cap{color:var(--paper)} .h2c.on .val.acc{color:#8E9DFF}
.h2note{margin-top:10px;font-size:14px;padding:8px 12px;border-radius:8px;background:var(--accent-wash);border-left:2px solid var(--accent)}
.gap-t{display:inline-block;font-weight:500;font-size:13px;background:var(--accent-wash);border-radius:6px;padding:1px 8px;margin:4px 4px 0 0}
@media(max-width:560px){.hero2 .h2row{grid-template-columns:1fr}.h2c + .h2c{padding-left:0;border-left:0;border-top:1px solid var(--line);padding-top:12px}}
'''
s = s.replace("</style>", css + "</style>", 1)
p.write_text(s)

t = R / "site2/_tests.html"; h = t.read_text()
h = h.replace('T("U7. Number tiles and 13 bar rows are clickable", $$(".tile.drillable").length===7 && $$(".hrow").length===13, `${$$(".tile.drillable").length} tiles, ${$$(".hrow").length} rows`);',
              'T("U7. Number tiles, both hero halves and 13 bar rows are clickable", $$(".tile.drillable").length===6 && $$(".h2c").length===2 && $$(".hrow").length===13, `${$$(".tile.drillable").length} tiles, ${$$(".hrow").length} rows`);')
h = h.replace('  T("U6. Hero number matches data", hero.startsWith(String(Y("installed_apps"))), hero);',
              '''  T("U6. Hero number matches data", hero.startsWith(String(Y("installed_apps"))), hero);
  click($('#grid [data-drill="gaps"]')); await wait(80);
  T("U32. 'Told you vs built' tile opens the gap list", $$("#drill .dr-row").length>0 && $("#drill").textContent.includes("never mentions"), `${$$("#drill .dr-row").length} apps`);''')
t.write_text(h)
print("card 3 applied")
