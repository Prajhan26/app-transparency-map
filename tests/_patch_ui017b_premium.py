"""ATM-UI-017: premium share card — catalog-card proportions, layout computed bottom-up (no empty space)."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()
a = s.index("async function makeCard(){"); b = s.index("async function openCard(){")
new = r'''async function makeCard(){
  const W = 1080, H = 1350, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d"); await document.fonts.ready;
  const F = (w, px) => `${w} ${px}px Geist, system-ui, sans-serif`, M = (w, px) => `${w} ${px}px "Geist Mono", ui-monospace, monospace`;
  const st = cardStats(), date = new Date(D.meta.generated_on).toLocaleDateString("en-IN", {month:"short", year:"numeric"});
  // page: soft grey with fine dashed guides (like a design canvas)
  x.fillStyle = "#F3F3F5"; x.fillRect(0, 0, W, H);
  x.strokeStyle = "#DADAE0"; x.lineWidth = 1.5; x.setLineDash([7, 8]);
  [[0, 58, W, 58], [0, H - 74, W, H - 74], [140, 0, 140, H], [W - 140, 0, W - 140, H]].forEach(([a1, b1, c1, d1]) => { x.beginPath(); x.moveTo(a1, b1); x.lineTo(c1, d1); x.stroke(); });
  x.setLineDash([]);
  // card
  const cx = 162, cy = 82, cw = W - 324, ch = H - 82 - 104, P = 22, r = 44;
  x.shadowColor = "rgba(10,10,20,.28)"; x.shadowBlur = 50; x.shadowOffsetY = 22;
  x.fillStyle = "#111113"; x.beginPath(); x.roundRect(cx, cy, cw, ch, r); x.fill();
  x.shadowColor = "transparent"; x.strokeStyle = "rgba(255,255,255,.06)"; x.lineWidth = 1.5; x.stroke();
  const ix = cx + P, iw = cw - 2 * P;
  // ---- bottom-up layout ----
  const barH = 64, barY = cy + ch - P - barH;
  const statsH = 112, statsY = barY - 22 - statsH;
  const divY = statsY - 20;
  const tagsH = 36, tagsY = divY - 24 - tagsH;
  const metaY = tagsY - 24;                 // baseline
  const titleY = metaY - 44;                // baseline
  const iy = cy + P, ih = titleY - 48 - iy; // image fills what is left
  // image
  try { const img = await loadImg("assets/share-cat.jpg");
    const k = Math.max(iw / img.width, ih / img.height), sw = iw / k, sh = ih / k;
    x.save(); x.beginPath(); x.roundRect(ix, iy, iw, ih, 26); x.clip();
    x.drawImage(img, (img.width - sw) / 2, (img.height - sh) * .3, sw, sh, ix, iy, iw, ih); x.restore();
    x.strokeStyle = "rgba(255,255,255,.08)"; x.lineWidth = 1.5; x.beginPath(); x.roundRect(ix, iy, iw, ih, 26); x.stroke();
  } catch (e) { x.fillStyle = "#1d1d1f"; x.beginPath(); x.roundRect(ix, iy, iw, ih, 26); x.fill(); }
  // caption pill on the photo
  x.font = F(500, 20); const cap = "me, after reading the privacy policies", capW = x.measureText(cap).width + 30;
  x.fillStyle = "rgba(15,15,18,.62)"; x.beginPath(); x.roundRect(ix + 16, iy + ih - 16 - 40, capW, 40, 20); x.fill();
  x.fillStyle = "#F3F1EC"; x.fillText(cap, ix + 31, iy + ih - 16 - 13);
  // title
  x.fillStyle = "#F5F4F1"; x.font = F(500, 40); x.fillText(`I checked ${st.n} of my app${st.n === 1 ? "" : "s"}`, ix, titleY);
  // meta row with a thin separator
  x.font = F(400, 21); x.fillStyle = "#9C9A95";
  const m1 = "📄  Their own privacy policies", m2 = `🗓  ${date}`;
  x.fillText(m1, ix, metaY); const m1w = x.measureText(m1).width;
  x.fillStyle = "#3a3a3f"; x.fillRect(ix + m1w + 18, metaY - 18, 1.5, 22);
  x.fillStyle = "#9C9A95"; x.fillText(m2, ix + m1w + 36, metaY);
  // tags (tinted, small, like the reference)
  const pal = [["rgba(139,92,246,.16)", "rgba(167,139,250,.45)", "#C4B5FD"], ["rgba(139,92,246,.16)", "rgba(167,139,250,.45)", "#C4B5FD"],
               ["rgba(16,185,129,.14)", "rgba(52,211,153,.42)", "#86EFAC"], ["rgba(59,130,246,.15)", "rgba(96,165,250,.45)", "#93C5FD"], ["rgba(59,130,246,.15)", "rgba(96,165,250,.45)", "#93C5FD"]];
  let tx = ix; x.font = F(500, 19);
  st.top.filter(t => t[1] > 0).forEach(([t, k], i) => { const label = `${LBL[t]} ${k}`, w = x.measureText(label).width + 24;
    if (tx + w > ix + iw) return;
    x.fillStyle = pal[i][0]; x.beginPath(); x.roundRect(tx, tagsY, w, tagsH, 8); x.fill();
    x.strokeStyle = pal[i][1]; x.lineWidth = 1.2; x.stroke();
    x.fillStyle = pal[i][2]; x.fillText(label, tx + 12, tagsY + 24); tx += w + 9; });
  // dashed divider
  x.strokeStyle = "#2f2f34"; x.lineWidth = 1.5; x.setLineDash([5, 6]); x.beginPath(); x.moveTo(ix, divY); x.lineTo(ix + iw, divY); x.stroke(); x.setLineDash([]);
  // stats: up to 3, zeros dropped
  const stats = [[st.other, "see my", "other apps", false], [st.gap, "never", "told me", true], [st.see, "see every", "app I have", false], [st.kept, "keep data", "after I delete", false]]
    .filter(z => z[0] > 0).slice(0, 3);
  if (!stats.length){ x.fillStyle = "#B9B6AF"; x.font = F(400, 28); x.fillText("None of my apps said anything worrying.", ix, statsY + 64); }
  const colW = iw / Math.max(stats.length, 1);
  stats.forEach(([v, l1, l2, flag], i) => { const sx = ix + i * colW;
    if (i) { x.fillStyle = "#2a2a2e"; x.fillRect(sx - 1, statsY + 10, 1.5, statsH - 20); }
    const px = i ? sx + 22 : sx;
    x.fillStyle = flag ? "#A5B1FF" : "#F5F4F1"; x.font = F(300, 62); x.fillText(String(v), px, statsY + 58);
    x.fillStyle = "#9C9A95"; x.font = F(400, 20); x.fillText((flag ? "🚩 " : "") + l1, px, statsY + 88); x.fillText(l2, px, statsY + 112); });
  // command bar
  const url = (location.host || "app-transparency-map") + location.pathname.replace(/index\.html$/, "");
  x.fillStyle = "#1E1E21"; x.beginPath(); x.roundRect(ix, barY, iw, barH, 14); x.fill();
  x.fillStyle = "#E7E5E0"; x.font = M(500, 21); x.fillText(`check yours → ${url}`.slice(0, 56), ix + 20, barY + 40);
  x.strokeStyle = "#7c7a75"; x.lineWidth = 1.8; x.beginPath(); x.roundRect(ix + iw - 46, barY + 22, 16, 18, 3); x.stroke();
  x.beginPath(); x.roundRect(ix + iw - 40, barY + 27, 16, 18, 3); x.stroke();
  // credit line under the card
  x.font = F(500, 22); const left = "App Transparency Map", sep = "  /  Semantic search by ", right = "HobbyLM-Embed";
  const total = x.measureText(left + sep + right).width; let fx = (W - total) / 2, fy = H - 30;
  x.fillStyle = "#18181b"; x.fillText(left, fx, fy); fx += x.measureText(left).width;
  x.fillStyle = "#77767f"; x.fillText(sep, fx, fy); fx += x.measureText(sep).width;
  x.fillStyle = "#18181b"; x.fillText(right, fx, fy);
  return c;
}
'''
s = s[:a] + new + s[b:]
p.write_text(s)
print("premium card applied")
