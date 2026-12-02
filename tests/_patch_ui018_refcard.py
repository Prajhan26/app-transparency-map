"""ATM-UI-018: share card redrawn to the reference catalog-card proportions."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()
a = s.index("async function makeCard(){"); b = s.index("async function openCard(){")
new = r'''async function makeCard(){
  const W = 1080, H = 1350, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d"); await document.fonts.ready;
  const F = (w, px) => `${w} ${px}px Geist, system-ui, sans-serif`;
  const st = cardStats(), date = new Date(D.meta.generated_on).toLocaleDateString("en-IN", {month:"short", year:"numeric"});
  // canvas with dashed guides
  x.fillStyle = "#F4F4F6"; x.fillRect(0, 0, W, H);
  x.strokeStyle = "#D9D9DF"; x.lineWidth = 1.5; x.setLineDash([7, 8]);
  const gx1 = 150, gx2 = W - 150, gy1 = 92, gy2 = H - 92;
  [[0, gy1, W, gy1], [0, gy2, W, gy2], [gx1, 0, gx1, H], [gx2, 0, gx2, H]].forEach(([a1, b1, c1, d1]) => { x.beginPath(); x.moveTo(a1, b1); x.lineTo(c1, d1); x.stroke(); });
  x.setLineDash([]);
  // card (reference proportions: 580 wide -> scale 1.3)
  const k = 1.3, cw = 580 * k, cx = (W - cw) / 2, pad = 18 * k, r = 28 * k;
  const iw = cw - 2 * pad, ih = iw;                       // square image
  const content = 24 + 34 + 22 + 30 + 52 + 40 + 22 + 30 + 60 + 22 + 56;   // measured stack below the image (px, already scaled)
  const ch = pad + ih + content + pad, cy = (H - ch) / 2 - 10;
  x.shadowColor = "rgba(12,12,20,.22)"; x.shadowBlur = 44; x.shadowOffsetY = 18;
  x.fillStyle = "#141416"; x.beginPath(); x.roundRect(cx, cy, cw, ch, r); x.fill(); x.shadowColor = "transparent";
  const ix = cx + pad, iy = cy + pad;
  try { const img = await loadImg("assets/share-cat.jpg");
    const s2 = Math.max(iw / img.width, ih / img.height), sw = iw / s2, sh = ih / s2;
    x.save(); x.beginPath(); x.roundRect(ix, iy, iw, ih, 16 * k); x.clip();
    x.drawImage(img, (img.width - sw) / 2, (img.height - sh) / 2, sw, sh, ix, iy, iw, ih); x.restore();
  } catch (e) { x.fillStyle = "#1d1d1f"; x.beginPath(); x.roundRect(ix, iy, iw, ih, 16 * k); x.fill(); }
  // title
  let y = iy + ih + 24 + 30;
  x.fillStyle = "#F2F1EE"; x.font = F(400, 30); x.fillText(`I checked ${st.n} of my app${st.n === 1 ? "" : "s"}`, ix, y);
  // meta row with line icons
  y += 40; x.lineWidth = 1.8; x.strokeStyle = "#A8A6A1"; x.fillStyle = "#A8A6A1"; x.font = F(400, 19);
  const docIcon = (px, py) => { x.beginPath(); x.moveTo(px, py - 15); x.lineTo(px + 10, py - 15); x.lineTo(px + 15, py - 10); x.lineTo(px + 15, py + 3); x.lineTo(px, py + 3); x.closePath(); x.stroke();
    x.beginPath(); x.moveTo(px + 4, py - 6); x.lineTo(px + 11, py - 6); x.moveTo(px + 4, py - 2); x.lineTo(px + 11, py - 2); x.stroke(); };
  const clockIcon = (px, py) => { x.beginPath(); x.arc(px + 8, py - 6, 9, 0, Math.PI * 2); x.stroke();
    x.beginPath(); x.moveTo(px + 8, py - 11); x.lineTo(px + 8, py - 6); x.lineTo(px + 12, py - 4); x.stroke(); };
  docIcon(ix + 2, y); const t1 = `${apps.length} privacy policies read`; x.fillText(t1, ix + 28, y);
  const sepX = ix + 28 + x.measureText(t1).width + 18; x.fillStyle = "#3b3b40"; x.fillRect(sepX, y - 18, 1.5, 22);
  x.fillStyle = "#A8A6A1"; clockIcon(sepX + 18, y); x.fillText(`Checked ${date}`, sepX + 44, y);
  // description (2 lines, carries the joke + the two strongest numbers)
  y += 38; x.fillStyle = "#E4E2DD"; x.font = F(400, 19);
  const bits = [];
  if (st.other) bits.push(`${st.other} say they can see my other apps`);
  if (st.gap) bits.push(`${st.gap} ask for things they never told me`);
  if (!bits.length && st.see) bits.push(`${st.see} are built to see every app I have`);
  const desc = "Me, after reading their privacy policies. " + (bits.length ? bits.join("; ") + "." : "Nothing worrying in mine.");
  y = wrap(x, desc, ix, y, iw, 28, 2);
  // tags
  y += 12; let tx = ix; x.font = F(400, 18);
  const pal = [["#231a3d", "#3d2f6b", "#A78BFA"], ["#231a3d", "#3d2f6b", "#A78BFA"], ["#13291f", "#1f4a36", "#6EE7B7"], ["#15233a", "#244066", "#93C5FD"], ["#15233a", "#244066", "#93C5FD"], ["#15233a", "#244066", "#93C5FD"]];
  st.top.filter(t => t[1] > 0).forEach(([t, kk], i) => { const label = `${LBL[t].toLowerCase()} ${kk}`, w = x.measureText(label).width + 20;
    if (tx + w > ix + iw) return;
    x.fillStyle = pal[i][0]; x.beginPath(); x.roundRect(tx, y, w, 32, 7); x.fill();
    x.strokeStyle = pal[i][1]; x.lineWidth = 1.3; x.stroke(); x.fillStyle = pal[i][2]; x.fillText(label, tx + 10, y + 22); tx += w + 8; });
  // dashed divider
  y += 32 + 22; x.strokeStyle = "#2d2d32"; x.lineWidth = 1.3; x.setLineDash([4, 5]); x.beginPath(); x.moveTo(ix, y); x.lineTo(ix + iw, y); x.stroke(); x.setLineDash([]);
  // tabs row (first one active, underlined)
  y += 40; x.font = F(400, 21);
  const tabs = [[st.gap, "Never told me", "flag"], [st.other, "Other apps", "dot"], [st.see, "Every app", "ring"]].filter(t => t[0] > 0);
  let tabX = ix + 12;
  (tabs.length ? tabs : [[0, "All clear", "dot"]]).forEach(([v, label, ic], i) => {
    const txt = `${label} ${v}`, w = x.measureText(txt).width + 30;
    if (ic === "flag") { x.fillStyle = "#EF4444"; x.beginPath(); x.moveTo(tabX, y - 16); x.lineTo(tabX + 14, y - 11); x.lineTo(tabX, y - 6); x.closePath(); x.fill(); x.fillStyle = "#9a9a9a"; x.fillRect(tabX - 1, y - 17, 2, 20); }
    else if (ic === "dot") { x.fillStyle = "#A78BFA"; x.beginPath(); x.arc(tabX + 6, y - 8, 6, 0, Math.PI * 2); x.fill(); }
    else { x.strokeStyle = "#7D8DFF"; x.lineWidth = 2.2; x.beginPath(); x.arc(tabX + 6, y - 8, 6, 0, Math.PI * 2); x.stroke(); }
    x.fillStyle = i ? "#A8A6A1" : "#F2F1EE"; x.fillText(txt, tabX + 22, y);
    if (!i) { x.fillStyle = "#E8E6E1"; x.fillRect(tabX - 12, y + 16, w + 22, 2.5); }
    tabX += w + 44; });
  // command bar
  y += 34; const url = (location.host || "app-transparency-map") + location.pathname.replace(/index\.html$/, "");
  x.fillStyle = "#1F1F22"; x.beginPath(); x.roundRect(ix, y, iw, 56, 10 * k); x.fill();
  x.fillStyle = "#E4E2DD"; x.font = F(400, 20); x.fillText(`check yours → ${url}`.slice(0, 58), ix + 16, y + 35);
  x.strokeStyle = "#8A8883"; x.lineWidth = 1.7; x.beginPath(); x.roundRect(ix + iw - 40, y + 17, 14, 16, 3); x.stroke(); x.beginPath(); x.roundRect(ix + iw - 34, y + 22, 14, 16, 3); x.stroke();
  // caption under the card, like the reference
  x.font = F(500, 20); const L1 = "App Transparency Map", L2 = "  /  Semantic search by ", L3 = "HobbyLM-Embed";
  let fx = (W - x.measureText(L1 + L2 + L3).width) / 2; const fy = gy2 + 46;
  x.fillStyle = "#18181b"; x.fillText(L1, fx, fy); fx += x.measureText(L1).width;
  x.fillStyle = "#7a7983"; x.fillText(L2, fx, fy); fx += x.measureText(L2).width;
  x.fillStyle = "#18181b"; x.fillText(L3, fx, fy);
  return c;
}
'''
s = s[:a] + new + s[b:]
p.write_text(s)
print("ATM-UI-018 applied")
