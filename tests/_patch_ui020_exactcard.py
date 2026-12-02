"""ATM-UI-020: share card uses the reference HTML's exact values (×1.3)."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()
a = s.index("async function makeCard(){"); b = s.index("async function openCard(){")
new = r'''async function makeCard(){
  const W = 1080, H = 1350, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d"); await document.fonts.ready;
  const k = 1.3, F = (w, px) => `${w} ${px * k}px Geist, Arial, sans-serif`;
  const st = cardStats(), date = new Date(D.meta.generated_on).toLocaleDateString("en-IN", {month:"short", year:"numeric"});
  // values from the reference HTML
  const cw = 580 * k, pad = 18 * k, rad = 29 * k, iw = cw - 2 * pad, ih = iw;
  // measure the stack under the image
  const lineH = 14 * 1.45 * k;
  x.font = F(400, 14);
  const bits = [];
  if (st.other) bits.push(`${st.other} say they can see my other apps`);
  if (st.gap) bits.push(`${st.gap} ask for things they never told me`);
  if (!bits.length && st.see) bits.push(`${st.see} are built to see every app I have`);
  const desc = "Me, after reading their privacy policies. " + (bits.length ? bits.join("; ") + "." : "Nothing worrying in mine.");
  const descLines = (() => { let n = 1, line = ""; for (const w of desc.split(" ")) { const t = line ? line + " " + w : w; if (x.measureText(t).width > iw && line) { n++; line = w; } else line = t; } return Math.min(n, 3); })();
  const stack = 21*k + 23*k + 10*k + 16*k + (16*k + descLines*lineH + 18*k) + 30*k + 18*k + 14*k + 46*k + 12*k + 48*k;
  const ch = pad + ih + stack + pad, cx = (W - cw) / 2, cy = Math.max(70, (H - ch) / 2 - 18);
  // page
  x.fillStyle = "#F7F7F8"; x.fillRect(0, 0, W, H);
  // dashed frame around the card (inset -20px)
  x.strokeStyle = "#DEDEE1"; x.lineWidth = 1.3; x.setLineDash([6, 6]);
  x.strokeRect(cx - 20*k, cy - 20*k, cw + 40*k, ch + 40*k); x.setLineDash([]);
  // card
  x.shadowColor = "rgba(0,0,0,.07)"; x.shadowBlur = 20*k; x.shadowOffsetY = 10*k;
  x.fillStyle = "#090909"; x.beginPath(); x.roundRect(cx, cy, cw, ch, rad); x.fill(); x.shadowColor = "transparent";
  const ix = cx + pad, iy = cy + pad;
  try { const img = await loadImg("assets/share-cat.jpg");
    const s2 = Math.max(iw / img.width, ih / img.height), sw = iw / s2, sh = ih / s2;
    x.save(); x.beginPath(); x.roundRect(ix, iy, iw, ih, 20*k); x.clip();
    x.drawImage(img, (img.width - sw) / 2, (img.height - sh) / 2, sw, sh, ix, iy, iw, ih); x.restore();
  } catch (e) { x.fillStyle = "#1c1c1c"; x.beginPath(); x.roundRect(ix, iy, iw, ih, 20*k); x.fill(); }
  // h1: 23px / 400 / -0.6px, margin 21 0 10
  let y = iy + ih + 21*k + 19*k;
  x.fillStyle = "#EEEEEE"; x.font = F(400, 23); if ("letterSpacing" in x) x.letterSpacing = `${-0.6*k}px`;
  x.fillText(`I checked ${st.n} of my app${st.n === 1 ? "" : "s"}`, ix, y);
  if ("letterSpacing" in x) x.letterSpacing = "0px";
  // meta: 14px #b8b8b8, gap 12, separator #292929
  y += 10*k + 17*k; x.font = F(400, 14); x.fillStyle = "#B8B8B8";
  const m1 = `↓  ${apps.length} privacy policies read`, m2 = `◷  Checked ${date}`;
  x.fillText(m1, ix, y); const sx = ix + x.measureText(m1).width + 12*k;
  x.fillStyle = "#292929"; x.fillRect(sx, y - 14*k, 1*k, 18*k);
  x.fillStyle = "#B8B8B8"; x.fillText(m2, sx + 12*k, y);
  // p: 14px #ddd, line-height 1.45, margin 16 0 18
  y += 16*k + 12*k; x.fillStyle = "#DDDDDD"; x.font = F(400, 14);
  y = wrap(x, desc, ix, y, iw, lineH, 3) - lineH;
  // tags: padding 5x7, radius 6, gap 7 — purple / cloud(green) / size(blue)
  y += 18*k + 6*k; let tx = ix; x.font = F(400, 14);
  const pal = [["#21172F", "#363044", "#A17BED"], ["#21172F", "#363044", "#A17BED"], ["#112E29", "#24554B", "#58D8BC"], ["#142B36", "#284C5D", "#69CBEA"], ["#142B36", "#284C5D", "#69CBEA"], ["#142B36", "#284C5D", "#69CBEA"]];
  const tagH = 14*k + 10*k + 2;
  st.top.filter(t => t[1] > 0).forEach(([t, kk], i) => {
    const label = `${LBL[t].toLowerCase().replace("ids", "IDs").replace("sms", "SMS")} ${kk}`, w = x.measureText(label).width + 14*k + 2;
    if (tx + w > ix + iw) return;
    x.fillStyle = pal[i][0]; x.beginPath(); x.roundRect(tx, y, w, tagH, 6*k); x.fill();
    x.strokeStyle = pal[i][1]; x.lineWidth = 1*k; x.stroke(); x.fillStyle = pal[i][2]; x.fillText(label, tx + 7*k + 1, y + tagH - 8*k); tx += w + 7*k; });
  // tabs: margin-top 18, padding-top 14, dashed top border #292929, justify-between
  y += tagH + 18*k; x.strokeStyle = "#292929"; x.lineWidth = 1*k; x.setLineDash([4*k, 4*k]);
  x.beginPath(); x.moveTo(ix, y); x.lineTo(ix + iw, y); x.stroke(); x.setLineDash([]);
  y += 14*k; const tabs = [[st.gap, "Never told me", "card"], [st.other, "Other apps", "dot"], [st.see, "Every app", "ring"], [st.kept, "Kept after delete", "sq"]].filter(t => t[0] > 0).slice(0, 4);
  const list = tabs.length ? tabs : [[0, "All clear", "dot"]];
  x.font = F(400, 15);
  const widths = list.map(([v, l]) => x.measureText(`${l} ${v}`).width + 22*k);
  const gapX = list.length > 1 ? (iw - widths.reduce((a2, b2) => a2 + b2, 0)) / (list.length - 1) : 0;
  let tX = ix; const ty = y + 12*k + 15*k;
  list.forEach(([v, label, ic], i) => { const w = widths[i];
    const icx = tX + 7*k, icy = ty - 5*k;
    if (ic === "card") { x.save(); x.translate(icx, icy); x.rotate(-0.22); x.fillStyle = "#EC8157"; x.beginPath(); x.roundRect(-5*k, -7*k, 10*k, 14*k, 2*k); x.fill(); x.restore(); x.fillStyle = "#EF3B2D"; x.save(); x.translate(icx, icy); x.rotate(-0.22); x.beginPath(); x.roundRect(-5*k, -7*k, 10*k, 14*k, 2*k); x.fill(); x.restore(); }
    else if (ic === "dot") { x.fillStyle = "#A17BED"; x.beginPath(); x.arc(icx, icy, 4.5*k, 0, Math.PI * 2); x.fill(); }
    else if (ic === "ring") { x.strokeStyle = "#69CBEA"; x.lineWidth = 1.6*k; x.beginPath(); x.arc(icx, icy, 4.5*k, 0, Math.PI * 2); x.stroke(); }
    else { x.strokeStyle = "#58D8BC"; x.lineWidth = 1.6*k; x.strokeRect(icx - 4.5*k, icy - 4.5*k, 9*k, 9*k); }
    x.fillStyle = i ? "#AAAAAA" : "#EEEEEE"; x.fillText(`${label} ${v}`, tX + 17*k, ty);
    if (!i) { x.fillStyle = "#777777"; x.fillRect(tX - 7*k, ty + 12*k + 2, w + 6*k, 2*k); }
    tX += w + gapX; });
  // command: margin-top 12, padding 13x12, radius 10, #1c1c1c, 16px text
  y = ty + 12*k + 2*k + 12*k; const url = (location.host || "app-transparency-map") + location.pathname.replace(/index\.html$/, "");
  const cmdH = 16*k + 26*k; x.fillStyle = "#1C1C1C"; x.beginPath(); x.roundRect(ix, y, iw, cmdH, 10*k); x.fill();
  x.fillStyle = "#DDDDDD"; x.font = F(400, 16); x.fillText(`check yours → ${url}`.slice(0, 54), ix + 12*k, y + cmdH / 2 + 6*k);
  x.strokeStyle = "#BBBBBB"; x.lineWidth = 1.4*k * .9;
  const cpx = ix + iw - 12*k - 20*k, cpy = y + (cmdH - 20*k) / 2, u = 20*k / 24;
  x.beginPath(); x.roundRect(cpx + 4*u, cpy + 7*u, 13*u, 14*u, 3*u); x.stroke();
  x.beginPath(); x.moveTo(cpx + 8*u, cpy + 7*u); x.lineTo(cpx + 8*u, cpy + 5*u); x.arcTo(cpx + 8*u, cpy + 2*u, cpx + 11*u, cpy + 2*u, 3*u); x.lineTo(cpx + 18*u, cpy + 2*u);
  x.arcTo(cpx + 21*u, cpy + 2*u, cpx + 21*u, cpy + 5*u, 3*u); x.lineTo(cpx + 21*u, cpy + 14*u); x.arcTo(cpx + 21*u, cpy + 17*u, cpx + 18*u, cpy + 17*u, 3*u); x.lineTo(cpx + 17*u, cpy + 17*u); x.stroke();
  // credit under the frame
  x.font = F(500, 15); const L1 = "App Transparency Map", L2 = "  /  Semantic search by ", L3 = "HobbyLM-Embed";
  let fx = (W - x.measureText(L1 + L2 + L3).width) / 2; const fy = Math.min(H - 24, cy + ch + 20*k + 44);
  x.fillStyle = "#18181b"; x.fillText(L1, fx, fy); fx += x.measureText(L1).width;
  x.fillStyle = "#7a7983"; x.fillText(L2, fx, fy); fx += x.measureText(L2).width;
  x.fillStyle = "#18181b"; x.fillText(L3, fx, fy);
  return c;
}
'''
s = s[:a] + new + s[b:]
p.write_text(s); print("ATM-UI-020 applied")
