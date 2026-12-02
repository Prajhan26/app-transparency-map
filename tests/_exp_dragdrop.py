"""Experiment (branch exp/drag-drop): 'Build your phone' — drag apps onto a phone, or tap to add."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()

# --- markup: replace the picker section ---
old = s[s.index('  <section id="pick">'):s.index('  <section id="numbers">')]
new = '''  <section id="pick">
    <div class="sh"><div class="num">01</div><div><h2>Build your phone</h2><p>Drag the apps you use onto the phone, or tap them. Watch what each one says it can take as it lands. Nothing leaves this page.</p></div></div>
    <div class="builder">
      <div class="shelf">
        <input class="search big-search" id="q" type="search" placeholder="Search apps" aria-label="Search apps" autocomplete="off">
        <div class="pop"><span class="mono">Popular in India</span><div class="tiles" id="popular"></div></div>
        <div class="tiles" id="results"></div>
        <div class="groups" id="groups"></div>
      </div>
      <div class="phone-col">
        <div class="phone" id="phone" aria-label="Your phone. Drop apps here.">
          <div class="notch"></div>
          <div class="ph-time mono" id="phTime">9:41</div>
          <div class="ph-grid" id="phGrid"></div>
          <div class="ph-empty" id="phEmpty">Drop your apps here</div>
        </div>
        <div class="ph-bar"><span class="count" id="count"></span>
          <span class="tray-btns"><button class="pill" id="all">Add all</button><button class="pill" id="none">Empty phone</button></span></div>
        <ol class="feed" id="feed" aria-live="polite"></ol>
      </div>
    </div>
  </section>

'''
s = s.replace(old, new, 1)

# --- logic: replace picker JS ---
old_js = s[s.index("const POPULAR = ["):s.index("function renderAll(){")]
new_js = '''const POPULAR = ["com.whatsapp","com.instagram.android","com.phonepe.app","com.google.android.apps.nbu.paisa.user","net.one97.paytm",
  "in.swiggy.android","com.application.zomato","com.flipkart.android","in.amazon.mShop.android.shopping","com.meesho.supply",
  "com.truecaller","com.ubercab","com.olacabs.customer","com.dream11.fantasy.cricket.football.kabaddi","com.nextbillion.groww","com.myntra.android"];
const initials = a => short(a.name).replace(/[^A-Za-z0-9 ]/g,"").split(" ").filter(Boolean).slice(0,2).map(w => w[0]).join("").toUpperCase();
const hue = a => [...a.package].reduce((h,c) => (h * 31 + c.charCodeAt(0)) % 360, 7);
const icon = a => `<span class="ico" style="--h:${hue(a)}">${esc(initials(a))}</span>`;
const badge = a => (a.built.can_see_all_apps ? '<i class="bd sq" title="Built to see every app"></i>' : "") + (isYes(a,"installed_apps") ? '<i class="bd dot" title="Says it can collect info about your other apps"></i>' : "");
const tile = a => `<button class="tile-app${picks.has(a.package) ? " in" : ""}" data-p="${esc(a.package)}" aria-pressed="${picks.has(a.package)}">${icon(a)}<span class="nm">${esc(short(a.name))}</span></button>`;
let openGroups = new Set(), feed = [];

function lines(a){
  const out = [];
  if (a.built.can_see_all_apps) out.push("is built to ask Android for a list of every app on your phone");
  if (isYes(a,"installed_apps")) out.push("says it can collect information about your other apps");
  const asks = a.built.status === "ok" && !a.built.old_report ? a.built.asks_for : [];
  const gap = asks.filter(t => ["contacts","sms","mic_camera","location","photos_files","call_logs"].includes(t) && a.says[t]?.answer === "NOT_MENTIONED");
  if (gap.length) out.push(`asks Android for your ${gap.map(t => LBL[t].toLowerCase()).join(", ")}, which its policy doesn’t mention`);
  if (isYes(a,"kept_after_delete")) out.push("says it can keep data after you delete your account");
  if (a.built.status === "ok" && a.built.trackers.length >= 10) out.push(`has ${a.built.trackers.length} trackers inside`);
  return out;
}
function add(p){
  if (picks.has(p)) return;
  picks.add(p); save();
  const a = apps.find(x => x.package === p), l = lines(a);
  feed.unshift({p, name: short(a.name), text: l[0] || "nothing on our list stood out", more: l.length - 1});
  feed = feed.slice(0, 6);
  renderPicker(); renderAll();
  const el = document.querySelector(`#phGrid [data-p="${CSS.escape(p)}"]`); if (el) { el.classList.add("pop-in"); }
}
function remove(p){ picks.delete(p); save(); feed = feed.filter(f => f.p !== p); renderPicker(); renderAll(); }

function renderPicker(){
  const q = $("#q").value.toLowerCase().trim();
  $("#q").placeholder = `Search ${apps.length} apps — try “loan”, “dating”, “bank”`;
  const hits = q ? apps.filter(a => (a.name + " " + a.group + " " + a.package).toLowerCase().includes(q)) : [];
  $("#results").innerHTML = q ? (hits.map(tile).join("") || '<p class="muted">No app matches.</p>') : "";
  $("#popular").innerHTML = POPULAR.map(p => apps.find(a => a.package === p)).filter(Boolean).slice(0, 10).map(tile).join("");
  $("#groups").innerHTML = groupsOf(apps).map(([g, as]) => `<details class="group" data-g="${esc(g)}" ${openGroups.has(g) ? "open" : ""}><summary><span>${esc(g)}</span><span class="mono">${as.length} apps</span></summary><div class="tiles">${as.map(tile).join("")}</div></details>`).join("");
  document.querySelectorAll("#groups details").forEach(d => d.ontoggle = () => { d.open ? openGroups.add(d.dataset.g) : openGroups.delete(d.dataset.g); });
  const mine = apps.filter(a => picks.has(a.package));
  $("#phGrid").innerHTML = mine.map(a => `<button class="ph-app" data-p="${esc(a.package)}" aria-label="Remove ${esc(short(a.name))}">${icon(a)}${badge(a)}<span class="nm">${esc(short(a.name))}</span></button>`).join("");
  $("#phEmpty").hidden = mine.length > 0;
  $("#count").textContent = mine.length ? `${mine.length} app${mine.length > 1 ? "s" : ""} on your phone · tap one to remove it` : "Your phone is empty. Numbers below show all apps.";
  $("#feed").innerHTML = feed.map(f => `<li><b>${esc(f.name)}</b> ${esc(f.text)}${f.more > 0 ? ` <span class="faint">+${f.more} more</span>` : ""}</li>`).join("");
  document.querySelectorAll("#phGrid .ph-app").forEach(b => b.onclick = () => remove(b.dataset.p));
  document.querySelectorAll("#pick .tile-app").forEach(b => wireDrag(b));
}

// drag with pointer events (mouse + touch); a tap without movement just adds the app
function wireDrag(b){
  b.onpointerdown = ev => {
    if (ev.button !== 0) return;
    const p = b.dataset.p, x0 = ev.clientX, y0 = ev.clientY; let ghost = null, moved = false;
    const phone = $("#phone");
    const move = e => {
      if (!moved && Math.hypot(e.clientX - x0, e.clientY - y0) < 8) return;
      if (!moved) { moved = true; ghost = b.cloneNode(true); ghost.className = "tile-app ghost"; document.body.appendChild(ghost); }
      e.preventDefault();
      ghost.style.left = e.clientX + "px"; ghost.style.top = e.clientY + "px";
      const r = phone.getBoundingClientRect();
      phone.classList.toggle("hot", e.clientX > r.left && e.clientX < r.right && e.clientY > r.top && e.clientY < r.bottom);
    };
    const up = e => {
      window.removeEventListener("pointermove", move); window.removeEventListener("pointerup", up);
      if (ghost) ghost.remove();
      const over = phone.classList.contains("hot"); phone.classList.remove("hot");
      if (!moved || over) add(p);
    };
    window.addEventListener("pointermove", move, {passive:false}); window.addEventListener("pointerup", up);
  };
  b.onclick = e => e.preventDefault();
  b.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); add(b.dataset.p); } };
}

'''
s = s.replace(old_js, new_js, 1)

# empty phone = numbers for all apps
s = s.replace("function sel(){ return apps.filter(a => picks.has(a.package)); }",
              "function sel(){ return picks.size ? apps.filter(a => picks.has(a.package)) : apps; }", 1)
# start with an empty phone unless the visitor already built one
s = s.replace("picks = new Set(Array.isArray(saved) && saved.length ? saved : apps.map(a => a.package));",
              "picks = new Set(Array.isArray(saved) ? saved.filter(p => apps.some(a => a.package === p)) : []);", 1)
s = s.replace('$("#none").onclick = () => { picks = new Set(); save(); renderPicker(); renderAll(); };',
              '$("#none").onclick = () => { picks = new Set(); feed = []; save(); renderPicker(); renderAll(); };', 1)

css = '''
/* experiment: build your phone */
.builder{display:grid;grid-template-columns:1fr 340px;gap:40px;align-items:start}
@media(max-width:860px){.builder{grid-template-columns:1fr}.phone-col{order:-1}}
.tiles{display:flex;flex-wrap:wrap;gap:8px;padding:8px 0}
.tile-app{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--line);background:var(--card);border-radius:12px;padding:6px 12px 6px 6px;font-size:13px;cursor:grab;touch-action:none;user-select:none}
.tile-app:hover{border-color:var(--ink)} .tile-app.in{opacity:.38}
.tile-app.ghost{position:fixed;z-index:50;pointer-events:none;transform:translate(-50%,-50%) rotate(-4deg);box-shadow:0 12px 30px rgba(0,0,0,.18);opacity:1}
.ico{width:30px;height:30px;border-radius:9px;display:inline-grid;place-items:center;font-size:11px;font-weight:600;color:#fff;background:hsl(var(--h) 45% 42%);flex:none;letter-spacing:.02em}
.phone-col{position:sticky;top:16px}
.phone{position:relative;border:10px solid var(--ink);border-radius:44px;background:var(--card);min-height:520px;padding:46px 16px 24px;transition:box-shadow .15s, transform .15s}
.phone.hot{box-shadow:0 0 0 6px var(--accent-wash),0 0 0 2px var(--accent);transform:scale(1.015)}
.notch{position:absolute;top:10px;left:50%;transform:translateX(-50%);width:84px;height:20px;border-radius:12px;background:var(--ink)}
.ph-time{position:absolute;top:12px;left:22px;color:var(--ink);font-size:11px}
.ph-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px 6px}
.ph-app{position:relative;display:flex;flex-direction:column;align-items:center;gap:5px;background:none;border:0;padding:0;font-size:10px;color:var(--ink2);cursor:pointer}
.ph-app .ico{width:48px;height:48px;border-radius:14px;font-size:14px}
.ph-app .nm{max-width:64px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ph-app .bd{position:absolute;top:-4px;width:14px;height:14px;border:2px solid var(--card)}
.ph-app .bd.sq{right:2px;border-radius:4px;background:var(--accent)}
.ph-app .bd.dot{left:2px;border-radius:50%;background:var(--accent)}
.ph-app.pop-in .ico{animation:popin .35s ease}
@keyframes popin{0%{transform:scale(.4)}70%{transform:scale(1.12)}100%{transform:scale(1)}}
@media (prefers-reduced-motion:reduce){.ph-app.pop-in .ico{animation:none}.phone{transition:none}}
.ph-empty{position:absolute;inset:46px 16px 24px;display:grid;place-items:center;border:2px dashed var(--line);border-radius:24px;color:var(--ink3);font-size:14px}
.ph-bar{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:12px;flex-wrap:wrap}
.ph-bar .count{margin:0;font-size:12px;color:var(--ink2)}
.feed{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:8px}
.feed li{font-size:13px;line-height:1.4;border-left:2px solid var(--accent);padding:6px 10px;background:var(--accent-wash);border-radius:0 8px 8px 0}
#pick .groups{display:block;margin-top:12px;border-top:1px solid var(--line)}
#pick details.group{border-bottom:1px solid var(--line)}
#pick details.group summary{display:flex;justify-content:space-between;align-items:center;padding:12px 2px;cursor:pointer;list-style:none;font-weight:500}
#pick details.group summary::-webkit-details-marker{display:none}
#pick details.group summary::after{content:"+";font-weight:300;font-size:20px;margin-left:12px}
#pick details.group[open] summary::after{content:"–"}
#pick details.group summary .mono{margin-left:auto}
'''
s = s.replace("</style>", css + "</style>", 1)
p.write_text(s)
print("experiment applied")
