"""ATM-UI-008: the six word-for-word fact cards become a centred slider (peek, arrows, swipe, autoplay)."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()

s = s.replace('  <div class="facts" id="facts"></div>',
'''  <div class="slider" id="slider" role="region" aria-roledescription="carousel" aria-label="What they told you, word for word">
    <div class="sl-track" id="facts"></div>
    <div class="sl-ctrl">
      <button class="sl-btn prev" id="slPrev" aria-label="Previous">←</button>
      <span class="sl-count mono" id="slCount">1 / 6</span>
      <button class="sl-btn next" id="slNext" aria-label="Next">→</button>
    </div>
  </div>''', 1)

old = s[s.index("  document.querySelectorAll(\".fact\").forEach(b => b.onclick = () => openDrawer(b.dataset.p));"):]
old = old[:old.index("\n}") + 2]
new = '''  document.querySelectorAll(".fact").forEach((b, i) => b.onclick = () => { if (i === slide) openDrawer(b.dataset.p); else go(i); });
  startSlider();
}
let slide = 0, slTimer = null;
function go(i){
  const cards = [...document.querySelectorAll("#facts .fact")], n = cards.length; if (!n) return;
  slide = (i + n) % n;
  cards.forEach((c, k) => {
    let d = k - slide; if (d > n / 2) d -= n; if (d < -n / 2) d += n;          // shortest way round
    const ad = Math.abs(d);
    c.style.transform = `translateX(calc(${d} * (100% + 24px))) scale(${ad ? .9 : 1})`;
    c.style.opacity = ad > 1 ? 0 : ad ? .42 : 1;
    c.style.zIndex = 10 - ad; c.style.pointerEvents = ad > 1 ? "none" : "auto";
    c.setAttribute("aria-hidden", ad ? "true" : "false"); c.tabIndex = ad ? -1 : 0;
    c.classList.toggle("active", !ad);
  });
  $("#slCount").textContent = `${slide + 1} / ${n}`;
}
function startSlider(){
  go(0);
  $("#slPrev").onclick = () => { go(slide - 1); restart(); };
  $("#slNext").onclick = () => { go(slide + 1); restart(); };
  const el = $("#slider");
  el.onkeydown = e => { if (e.key === "ArrowLeft") { go(slide - 1); restart(); } if (e.key === "ArrowRight") { go(slide + 1); restart(); } };
  let x0 = null;
  el.onpointerdown = e => { x0 = e.clientX; };
  el.onpointerup = e => { if (x0 === null) return; const dx = e.clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) { go(slide + (dx < 0 ? 1 : -1)); restart(); } };
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const stop = () => { clearInterval(slTimer); slTimer = null; };
  window.restart = () => { stop(); if (!calm) slTimer = setInterval(() => go(slide + 1), 6500); };
  el.onmouseenter = stop; el.onmouseleave = restart; el.addEventListener("focusin", stop); el.addEventListener("focusout", restart);
  restart();
}
'''
s = s.replace(old, new, 1)
s = s.replace("function startSlider(){\n  go(0);", "function restart(){ window.restart && window.restart(); }\nfunction startSlider(){\n  go(0);", 1)

css = '''
/* ATM-UI-008 slider */
.slider{position:relative;margin-top:30px;padding:6px 0 0;overflow:hidden;outline:none}
.sl-track{display:grid;justify-items:center;padding:8px 0 4px}
.sl-track .fact{grid-area:1/1;width:min(620px,84%);background:var(--card);border:1px solid var(--line);border-radius:18px;padding:26px 28px 22px!important;
  transition:transform .55s cubic-bezier(.2,.7,.2,1),opacity .45s,box-shadow .3s;box-shadow:0 1px 0 rgba(0,0,0,.03)}
.sl-track .fact.active{box-shadow:0 24px 50px -28px rgba(0,0,0,.35);border-color:var(--ink)}
.sl-track .fact:not(.active){cursor:pointer}
.sl-track .fact .big{font-size:clamp(24px,2.6vw,34px)}
.sl-track .fact q{font-size:15px}
.sl-ctrl{display:flex;justify-content:center;align-items:center;gap:18px;margin-top:22px}
.sl-btn{width:52px;height:52px;border-radius:50%;border:0;font-size:20px;line-height:1;display:grid;place-items:center;transition:transform .15s}
.sl-btn.prev{background:var(--line);color:var(--ink)} .sl-btn.next{background:var(--accent);color:#fff}
.sl-btn:hover{transform:scale(1.06)} .sl-btn:active{transform:scale(.96)}
.sl-count{min-width:44px;text-align:center}
@media (prefers-reduced-motion:reduce){.sl-track .fact{transition:none}}
@media(max-width:600px){.sl-track .fact{width:88%}}
'''
s = s.replace("</style>", css + "</style>", 1)
p.write_text(s)
print("ATM-UI-008 applied")
