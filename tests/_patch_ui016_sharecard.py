"""ATM-UI-016: 'Make my card' — a shareable PNG (catalog-card style, cat in the frame, counts only)."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()
def rep(a, b):
    global s
    assert a in s, a[:80]; s = s.replace(a, b, 1)

rep('''          <button class="act-btn" id="actShare">Share this page →</button></div>''',
    '''          <div class="act-btns"><button class="act-btn" id="actCard">Make my card →</button><button class="act-btn ghost" id="actShare">Share this page</button></div></div>''')

modal = '''
<div class="cm" id="cardModal" hidden role="dialog" aria-modal="true" aria-labelledby="cmTitle">
  <div class="cm-box">
    <div class="cm-h"><b id="cmTitle">Your card</b><button class="close" id="cmClose" aria-label="Close">×</button></div>
    <img id="cmImg" alt="Your App Transparency Map card">
    <p class="cm-note">Counts only. No app names are on the card.</p>
    <div class="cm-btns">
      <button class="act-btn" id="cmShare">Share image</button>
      <a class="act-btn ghost" id="cmDl" download="my-apps-card.png">Download</a>
      <a class="act-btn ghost" id="cmX" target="_blank" rel="noopener">Post on X</a>
    </div>
  </div>
</div>
'''
rep('<div class="tip" id="tip" role="tooltip"></div>', '<div class="tip" id="tip" role="tooltip"></div>' + modal)

js = r'''
// ---------- ATM-UI-016 share card ----------
function cardStats(){
  const s = sel(), n = s.length;
  return { n, other: s.filter(a => isYes(a, "installed_apps")).length,
    see: s.filter(a => a.built.can_see_all_apps).length,
    gap: s.filter(a => gapsOf(a).length || oldGapsOf(a).length).length,
    kept: s.filter(a => isYes(a, "kept_after_delete")).length,
    top: Object.keys(LBL).map(t => [t, s.filter(a => isYes(a, t)).length]).sort((a, b) => b[1] - a[1]).slice(0, 5) };
}
function loadImg(src){ return new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; }); }
function wrap(ctx, text, x, y, maxW, lh, maxLines = 4){
  const words = text.split(" "); let line = "", lines = 0;
  for (const w of words){ const t = line ? line + " " + w : w;
    if (ctx.measureText(t).width > maxW && line){ ctx.fillText(line, x, y); y += lh; line = w; if (++lines >= maxLines - 1) { } }
    else line = t; }
  if (line) { ctx.fillText(line, x, y); y += lh; }
  return y;
}
async function makeCard(){
  const W = 1080, H = 1350, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d"); await document.fonts.ready;
  const F = (w, px) => `${w} ${px}px Geist, system-ui, sans-serif`, M = px => `500 ${px}px "Geist Mono", ui-monospace, monospace`;
  const st = cardStats(), date = new Date(D.meta.generated_on).toLocaleDateString("en-IN", {month:"short", year:"numeric"});
  // page + dashed guides
  x.fillStyle = "#F2F2F4"; x.fillRect(0, 0, W, H);
  x.strokeStyle = "#D6D6DC"; x.lineWidth = 2; x.setLineDash([10, 10]);
  [[0, 56, W, 56], [0, H - 70, W, H - 70], [128, 0, 128, H], [W - 128, 0, W - 128, H]].forEach(([a, b, c2, d]) => { x.beginPath(); x.moveTo(a, b); x.lineTo(c2, d); x.stroke(); });
  x.setLineDash([]);
  // card
  const cx = 150, cy = 78, cw = W - 300, ch = H - 170;
  x.shadowColor = "rgba(0,0,0,.25)"; x.shadowBlur = 40; x.shadowOffsetY = 18;
  x.fillStyle = "#121214"; x.beginPath(); x.roundRect(cx, cy, cw, ch, 46); x.fill();
  x.shadowColor = "transparent";
  // image
  const ix = cx + 22, iy = cy + 22, iw = cw - 44, ih = 470;
  try { const img = await loadImg("assets/share-cat.jpg");
    const r = Math.max(iw / img.width, ih / img.height), sw = iw / r, sh = ih / r;
    x.save(); x.beginPath(); x.roundRect(ix, iy, iw, ih, 28); x.clip();
    x.drawImage(img, (img.width - sw) / 2, (img.height - sh) * .35, sw, sh, ix, iy, iw, ih);
    const g = x.createLinearGradient(0, iy + ih - 150, 0, iy + ih); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,.55)");
    x.fillStyle = g; x.fillRect(ix, iy, iw, ih); x.restore();
  } catch (e) { x.fillStyle = "#1d1d1f"; x.beginPath(); x.roundRect(ix, iy, iw, ih, 28); x.fill(); }
  x.fillStyle = "#fff"; x.font = F(500, 30); x.fillText("me, after finally reading the privacy policies", ix + 26, iy + ih - 30);
  // title + meta
  let y = iy + ih + 64;
  x.fillStyle = "#F3F1EC"; x.font = F(500, 40); x.fillText("My apps, by their own privacy policies", ix, y);
  y += 42; x.fillStyle = "#A7A49E"; x.font = F(400, 24);
  x.fillText(`📱 ${st.n} apps checked    ·    🗓 ${date}`, ix, y);
  // description
  y += 50; x.fillStyle = "#DAD7D1"; x.font = F(400, 27);
  y = wrap(x, `Before I tapped “I agree”, nobody told me this. ${st.kept} of my apps say they can keep my data after I delete my account.`, ix, y, iw, 38, 3);
  // tags
  y += 8; let tx = ix; x.font = F(500, 22);
  const pal = [["#2b2140", "#B79CFF"], ["#1f2a3f", "#8FB4FF"], ["#1d3227", "#7FD6A2"], ["#1f2a3f", "#8FB4FF"], ["#2b2140", "#B79CFF"]];
  st.top.forEach(([t, k], i) => { const label = `${LBL[t]} ${k}`, w = x.measureText(label).width + 28;
    if (tx + w > ix + iw) return; x.fillStyle = pal[i][0]; x.beginPath(); x.roundRect(tx, y, w, 40, 10); x.fill();
    x.strokeStyle = pal[i][1] + "66"; x.lineWidth = 1.5; x.stroke(); x.fillStyle = pal[i][1]; x.fillText(label, tx + 14, y + 28); tx += w + 10; });
  // dashed divider
  y += 70; x.strokeStyle = "#3a3a3f"; x.setLineDash([6, 6]); x.beginPath(); x.moveTo(ix, y); x.lineTo(ix + iw, y); x.stroke(); x.setLineDash([]);
  // three stats (like the tabs row)
  y += 20; const colW = iw / 3;
  [[st.other, "say they can see", "my other apps"], [st.see, "are built to see", "every app I have"], [st.gap, "🚩 ask for things", "they never told me"]].forEach(([v, a, b], i) => {
    const sx = ix + i * colW; x.fillStyle = i === 2 ? "#9DABFF" : "#F3F1EC"; x.font = F(300, 72); x.fillText(String(v), sx, y + 66);
    x.fillStyle = "#B9B6AF"; x.font = F(400, 22); x.fillText(a, sx, y + 104); x.fillText(b, sx, y + 132);
    if (i === 0) { x.fillStyle = "#ECEAE5"; x.fillRect(sx, y + 150, colW - 30, 3); } });
  // command bar
  const by = cy + ch - 96, url = (location.host || "app-transparency-map") + location.pathname.replace(/index\.html$/, "");
  x.fillStyle = "#222225"; x.beginPath(); x.roundRect(ix, by, iw, 70, 16); x.fill();
  x.fillStyle = "#ECEAE5"; x.font = M(24); x.fillText(`check yours → ${url}`.slice(0, 52), ix + 24, by + 44);
  x.strokeStyle = "#8d8b86"; x.lineWidth = 2; x.strokeRect(ix + iw - 52, by + 22, 20, 22); x.strokeRect(ix + iw - 44, by + 28, 20, 22);
  // footer
  x.fillStyle = "#16161a"; x.font = F(500, 24);
  const foot = "App Transparency Map  /  Semantic search by HobbyLM-Embed";
  x.fillText(foot, (W - x.measureText(foot).width) / 2, H - 28);
  return c;
}
async function openCard(){
  const c = await makeCard(), url = c.toDataURL("image/png");
  $("#cmImg").src = url; $("#cmDl").href = url;
  const st = cardStats(), page = location.origin + location.pathname;
  const text = `I checked ${st.n} of my apps. ${st.other} say in their privacy policy they can collect info about my other apps, ${st.see} are built to see every app on my phone. Check yours:`;
  $("#cmX").href = "https://x.com/intent/post?text=" + encodeURIComponent(text) + "&url=" + encodeURIComponent(page);
  $("#cmShare").onclick = async () => { try { const blob = await (await fetch(url)).blob(), file = new File([blob], "my-apps-card.png", {type: "image/png"});
      if (navigator.canShare && navigator.canShare({files: [file]})) { await navigator.share({files: [file], text, url: page}); return; } } catch (e) { return; }
    $("#cmDl").click(); };
  $("#cardModal").hidden = false; $("#cmClose").focus();
}
'''
rep("function openFromHash(){", js + "function openFromHash(){")
rep('''  const b = $("#actShare"); if (!b) return;''', '''  const mc = $("#actCard"); if (mc) mc.onclick = openCard;
  $("#cmClose").onclick = () => $("#cardModal").hidden = true;
  $("#cardModal").onclick = e => { if (e.target.id === "cardModal") $("#cardModal").hidden = true; };
  document.addEventListener("keydown", e => { if (e.key === "Escape") $("#cardModal").hidden = true; });
  const b = $("#actShare"); if (!b) return;''')
rep('b.textContent = "✓ Link copied"; setTimeout(() => b.textContent = "Share this page →", 1600);', 'b.textContent = "✓ Link copied"; setTimeout(() => b.textContent = "Share this page", 1600);')

css = '''
/* ATM-UI-016 share card */
.act-btns{margin-top:auto;display:flex;flex-wrap:wrap;gap:8px}
.act-btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line);text-decoration:none;display:inline-block}
.cm{position:fixed;inset:0;z-index:40;background:rgba(0,0,0,.55);display:grid;place-items:center;padding:16px}
.cm[hidden]{display:none}
.cm-box{background:var(--paper);border-radius:20px;padding:16px;width:min(460px,100%);max-height:94vh;overflow:auto;display:flex;flex-direction:column;gap:10px}
.cm-h{display:flex;justify-content:space-between;align-items:center}
.cm-box img{width:100%;height:auto;border-radius:12px;display:block;background:#eee}
.cm-note{margin:0;font-size:12px;color:var(--ink2)}
.cm-btns{display:flex;flex-wrap:wrap;gap:8px}
.cm-btns .act-btn{margin:0}
'''
s = s.replace("</style>", css + "</style>", 1)
p.write_text(s)

t = R / "site2/_tests.html"; h = t.read_text()
a = '  T("U39.'
h = h.replace(a, '''  click($("#actCard")); await wait(2500);
  const ci=$("#cmImg"); T("U41. 'Make my card' builds a 1080x1350 image and opens it", !$("#cardModal").hidden && ci.naturalWidth===1080 && ci.naturalHeight===1350 && ci.src.length>50000, `${ci.naturalWidth}x${ci.naturalHeight}, ${Math.round(ci.src.length/1024)} KB`);
  T("U42. The card offers Download and Post on X, with no app names in the post text", $("#cmDl").href.startsWith("data:image/png") && $("#cmX").href.startsWith("https://x.com/intent/post") && !DD0.apps.some(a=>decodeURIComponent($("#cmX").href).includes(a.name)));
  $("#cmClose").click(); await wait(50);
''' + a, 1)
t.write_text(h)
print("ATM-UI-016 applied")
