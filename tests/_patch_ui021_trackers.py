"""ATM-UI-021: section 04 trackers chart -> readable ranked list (top 15, 'show all')."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()
a = s.index("  // lollipops: trackers per app, ranked ascending (dark panel)")
b = s.index("  const qa = apps.filter(a => a.built.can_see_all_apps);")
new = r'''  // ATM-UI-021: trackers as a readable ranked list
  const rep = apps.filter(a => a.built.status === "ok").sort((a, b) => b.built.trackers.length - a.built.trackers.length || short(a.name).localeCompare(short(b.name)));
  const mx = Math.max(1, ...rep.map(a => a.built.trackers.length));
  let showAllT = false;
  const drawT = () => {
    const list = showAllT ? rep : rep.slice(0, 15);
    $("#lolli").innerHTML = `<ol class="tr-list">${list.map((a, i) => { const v = a.built.trackers.length;
      return `<li data-p="${esc(a.package)}" tabindex="0"><span class="tr-rank">${i + 1}</span><span class="tr-name">${esc(short(a.name))}${a.built.old_report ? ` <em>${yr(a)}</em>` : ""}</span>
        <span class="tr-bar"><span style="width:${Math.max(2, v / mx * 100)}%"></span><i class="${a.built.can_see_all_apps ? "see" : ""} ${a.built.old_report ? "old" : ""}" style="left:${Math.max(2, v / mx * 100)}%"></i></span>
        <span class="tr-v">${v}</span></li>`; }).join("")}</ol>
      <button class="tr-more" id="trMore">${showAllT ? "Show top 15" : `Show all ${rep.length} apps`}</button>`;
    $("#trMore").onclick = () => { showAllT = !showAllT; drawT(); };
    document.querySelectorAll("#lolli li[data-p]").forEach(li => {
      li.onclick = () => openDrawer(li.dataset.p);
      li.onkeydown = e => { if (e.key === "Enter") openDrawer(li.dataset.p); };
      const a = rep.find(z => z.package === li.dataset.p);
      li.onmousemove = ev => showTip(ev, `<b>${esc(short(a.name))}</b><br>${a.built.trackers.length} tracking add-ons: ${a.built.trackers.slice(0, 8).map(t => esc(t.name)).join(", ")}${a.built.trackers.length > 8 ? "…" : ""}<span class="s">Exodus report ${esc(a.built.report_date)}${a.built.old_report ? " · over a year old" : ""}</span>`);
      li.onmouseleave = hideTip;
    });
  };
  drawT();

'''
s = s[:a] + new + s[b:]
s = s.replace('''        <div class="mono">Trackers inside · one stem per app · ranked</div>''', '''        <div class="mono">Trackers inside · most first</div>''', 1)
s = s.replace('''        <div class="mono" style="margin-top:6px">● asks to see every app &nbsp; ○ report over a year old</div>''',
              '''        <div class="mono" style="margin-top:10px"><span class="tr-key see"></span> built to see every app &nbsp; <span class="tr-key old"></span> report over a year old (year shown)</div>''', 1)
css = '''
/* ATM-UI-021 trackers ranked list */
.tr-list{list-style:none;margin:0;padding:0;display:grid;gap:2px}
.tr-list li{display:grid;grid-template-columns:26px minmax(110px,190px) 1fr 34px;gap:12px;align-items:center;padding:7px 6px;border-radius:8px;cursor:pointer}
.tr-list li:hover,.tr-list li:focus-visible{background:rgba(255,255,255,.05)}
.tr-rank{font-family:var(--mono);font-size:11px;color:var(--dark-ink2);text-align:right}
.tr-name{font-size:14px;color:var(--dark-ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tr-name em{font-style:normal;font-family:var(--mono);font-size:10px;color:#E2B85C;margin-left:4px}
.tr-bar{position:relative;height:10px}
.tr-bar > span{position:absolute;left:0;top:4px;height:2px;background:var(--dark-ink2);border-radius:2px}
.tr-bar i{position:absolute;top:0;width:10px;height:10px;margin-left:-5px;border-radius:50%;background:var(--dark-ink);box-shadow:0 0 0 2px var(--dark)}
.tr-bar i.see{background:var(--accent)} .tr-bar i.old{background:var(--dark);box-shadow:0 0 0 2px var(--dark),inset 0 0 0 2px var(--dark-ink)}
.tr-bar i.see.old{box-shadow:0 0 0 2px var(--dark),inset 0 0 0 2px var(--accent)}
.tr-v{font-family:var(--mono);font-size:13px;color:var(--dark-ink);text-align:right}
.tr-more{margin-top:14px;border:1px solid var(--dark-line);background:transparent;color:var(--dark-ink);border-radius:999px;padding:9px 16px;font-size:13px}
.tr-more:hover{border-color:var(--dark-ink2)}
.tr-key{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--accent);vertical-align:0}
.tr-key.old{background:transparent;box-shadow:inset 0 0 0 2px var(--dark-ink2)}
@media(max-width:560px){.tr-list li{grid-template-columns:22px minmax(90px,1fr) 1fr 28px;gap:8px}}
'''
s = s.replace("</style>", css + "</style>", 1)
p.write_text(s)

t = R / "site2/_tests.html"; h = t.read_text()
a2 = '  T("U39.'
h = h.replace(a2, '''  const repN=DD0.apps.filter(a=>a.built.status==="ok").length, topT2=[...DD0.apps].filter(a=>a.built.status==="ok").sort((a,b)=>b.built.trackers.length-a.built.trackers.length)[0];
  T("U43. Trackers list shows top 15, most first, and expands to all", $$("#lolli li").length===15 && $("#lolli .tr-v").textContent===String(topT2.built.trackers.length) && (click($("#trMore")), $$("#lolli li").length===repN), `${$$("#lolli li").length} rows after expand`);
  click($("#trMore"));
''' + a2, 1)
t.write_text(h)
print("ATM-UI-021 applied")
