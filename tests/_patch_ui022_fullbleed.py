"""ATM-UI-022: share card = full-bleed dark reference (exact values ×1080/1024), height from content."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()
a = s.index("async function makeCard(){"); b = s.index("async function openCard(){")
new = r'''async function makeCard(){
  await document.fonts.ready;
  const W = 1080, S = W / 1024, F = (w, px) => `${w} ${px * S}px Geist, Arial, Helvetica, sans-serif`;
  const st = cardStats(), date = new Date(D.meta.generated_on).toLocaleDateString("en-IN", {month:"short", year:"numeric"});
  const padX = 42 * S, contentW = W - 2 * padX;
  const bits = [];
  if (st.other) bits.push(`${st.other} say they can see my other apps`);
  if (st.gap) bits.push(`${st.gap} ask for things they never told me`);
  if (!bits.length && st.see) bits.push(`${st.see} are built to see every app I have`);
  const desc = "Me, after reading their privacy policies. " + (bits.length ? bits.join("; ") + "." : "Nothing worrying in mine.");
  const tabsAll = [[st.gap, "Never told me", "card"], [st.other, "Other apps", "dot"], [st.see, "Every app", "ring"], [st.kept, "Kept after delete", "sq"]].filter(t => t[0] > 0);
  const tagsAll = st.top.filter(t => t[1] > 0);
  const url = (location.host || "app-transparency-map") + location.pathname.replace(/index\.html$/, "");
  // measure with a scratch context
  const m = document.createElement("canvas").getContext("2d");
  const lines = (txt, font, maxW) => { m.font = font; const out = []; let line = "";
    for (const w of txt.split(" ")) { const t = line ? line + " " + w : w; if (m.measureText(t).width > maxW && line) { out.push(line); line = w; } else line = t; }
    if (line) out.push(line); return out.slice(0, 3); };
  const descL = lines(desc, F(400, 24), contentW);
  // tags rows
  m.font = F(400, 24); const tagH = (24 * 1.2 + 18) * S + 2, tagRows = []; let row = [], rw = 0;
  tagsAll.forEach(([t, k]) => { const label = `${LBL[t].toLowerCase().replace("ids", "IDs").replace("sms", "SMS")} ${k}`, w = m.measureText(label).width + 22 * S + 2;
    if (rw + w > contentW && row.length) { tagRows.push(row); row = []; rw = 0; } row.push([label, w]); rw += w + 12 * S; });
  if (row.length) tagRows.push(row); const tagRowsUse = tagRows.slice(0, 2);
  // tabs that fit
  m.font = F(400, 28); let tabs = tabsAll.length ? tabsAll : [[0, "All clear", "dot"]];
  const tabW = t => m.measureText(`${t[1]} ${t[0]}`).width + (31 + 10 + 18) * S;
  while (tabs.length > 1 && tabs.reduce((n, t) => n + tabW(t), 0) + (tabs.length - 1) * 20 * S > contentW) tabs = tabs.slice(0, -1);
  // heights (reference values × S)
  const photoW = W - 8 * S, photoH = photoW * 938 / 1016;
  const h1H = 40 * 1.2 * S, metaH = 25 * S, descH = descL.length * 24 * 1.38 * S;
  const tagsBlock = tagRowsUse.length * tagH + (tagRowsUse.length - 1) * 12 * S;
  const tabsBlock = (32 + 32) * S + (28 * 1.2 + 28 + 2) * S, cmdH = (24 * 2 + 28 * 1.2) * S;
  const H = Math.round(4 * S + photoH + 32 * S + h1H + 18 * S + metaH + 27 * S + descH + 34 * S + tagsBlock + tabsBlock + 24 * S + cmdH + 66 * S);
  const c = document.createElement("canvas"); c.width = W; c.height = H; const x = c.getContext("2d");
  x.fillStyle = "#080808"; x.fillRect(0, 0, W, H);
  // photo
  const px = 4 * S, py = 4 * S;
  try { const img = await loadImg("assets/share-cat.jpg");
    const k2 = Math.max(photoW / img.width, photoH / img.height), sw = photoW / k2, sh = photoH / k2;
    x.save(); x.beginPath(); x.roundRect(px, py, photoW, photoH, 22 * S); x.clip();
    x.drawImage(img, (img.width - sw) / 2, (img.height - sh) / 2, sw, sh, px, py, photoW, photoH); x.restore();
  } catch (e) { x.fillStyle = "#1c1c1c"; x.beginPath(); x.roundRect(px, py, photoW, photoH, 22 * S); x.fill(); }
  // h1
  let y = py + photoH + 32 * S; const X0 = padX;
  x.fillStyle = "#EDEDED"; x.font = F(400, 40); if ("letterSpacing" in x) x.letterSpacing = `${-1 * S}px`;
  x.textBaseline = "top"; x.fillText(`I checked ${st.n} of my app${st.n === 1 ? "" : "s"}`, X0, y + (h1H - 40 * S) / 2);
  if ("letterSpacing" in x) x.letterSpacing = "0px";
  y += h1H + 18 * S;
  // meta with the reference's SVG icons
  const icon = (d, ix, iy) => { x.save(); x.translate(ix, iy); x.scale(25 * S / 24, 25 * S / 24); x.strokeStyle = "#BEBEBE"; x.lineWidth = 1.3; x.lineCap = "round"; x.lineJoin = "round";
    d.forEach(pth => x.stroke(new Path2D(pth))); x.restore(); };
  x.font = F(400, 23); x.fillStyle = "#BEBEBE";
  icon(["M12 2v13m-5-5 5 5 5-5", "M7 7H5a3 3 0 0 0-3 3v9a3 3 0 0 0 3 3h14a3 3 0 0 0 3-3v-9a3 3 0 0 0-3-3h-2"], X0, y);
  const t1 = `${apps.length} privacy policies read`; x.fillText(t1, X0 + 37 * S, y + 1 * S);
  const sep = X0 + 37 * S + x.measureText(t1).width + 23 * S; x.fillStyle = "#383838"; x.fillRect(sep, y - 2 * S, 1, 29 * S);
  icon(["M3 10a9 9 0 1 1 1 7", "M3 4v6h6", "M12 7v5l3 2"], sep + 23 * S, y);
  x.fillStyle = "#BEBEBE"; x.fillText(`Checked ${date}`, sep + 23 * S + 37 * S, y + 1 * S);
  y += metaH + 27 * S;
  // description
  x.fillStyle = "#E0E0E0"; x.font = F(400, 24); if ("letterSpacing" in x) x.letterSpacing = `${-0.4 * S}px`;
  descL.forEach((ln, i) => x.fillText(ln, X0, y + i * 24 * 1.38 * S + 3 * S));
  if ("letterSpacing" in x) x.letterSpacing = "0px";
  y += descH + 34 * S;
  // tags (reference palette)
  const pal = [["#20152E", "#53317E", "#A677EC"], ["#20152E", "#53317E", "#A677EC"], ["#092E28", "#127666", "#54D5B9"], ["#132B36", "#2D6178", "#69CBEA"], ["#132B36", "#2D6178", "#69CBEA"], ["#132B36", "#2D6178", "#69CBEA"]];
  let ti = 0; x.font = F(400, 24);
  tagRowsUse.forEach((rowT, r) => { let tx = X0; const ty = y + r * (tagH + 12 * S);
    rowT.forEach(([label, w]) => { const pc = pal[Math.min(ti++, pal.length - 1)];
      x.fillStyle = pc[0]; x.beginPath(); x.roundRect(tx, ty, w, tagH, 12 * S); x.fill(); x.strokeStyle = pc[1]; x.lineWidth = 1; x.stroke();
      x.fillStyle = pc[2]; x.fillText(label, tx + 11 * S + 1, ty + 9 * S + 1); tx += w + 12 * S; }); });
  y += tagsBlock + 32 * S;
  // tabs
  x.strokeStyle = "#333"; x.lineWidth = 1; x.setLineDash([4 * S, 4 * S]); x.beginPath(); x.moveTo(X0, y); x.lineTo(X0 + contentW, y); x.stroke(); x.setLineDash([]);
  y += 32 * S; x.font = F(400, 28);
  const widths = tabs.map(tabW), gapX = tabs.length > 1 ? (contentW - widths.reduce((n, w) => n + w, 0)) / (tabs.length - 1) : 0;
  let tX = X0; const rowY = y + 14 * S, rowH = 28 * 1.2 * S;
  tabs.forEach((t, i) => { const [v, label, ic] = t, w = widths[i], cxI = tX + 9 * S + 15 * S, cyI = rowY + rowH / 2;
    if (ic === "card") { x.save(); x.translate(cxI, cyI); x.rotate(-0.22); x.fillStyle = "#EF3B2D"; x.beginPath(); x.roundRect(-9 * S, -12 * S, 18 * S, 25 * S, 3 * S); x.fill(); x.restore(); }
    else if (ic === "dot") { x.fillStyle = "#A677EC"; x.beginPath(); x.arc(cxI, cyI, 8 * S, 0, Math.PI * 2); x.fill(); }
    else if (ic === "ring") { x.strokeStyle = "#69CBEA"; x.lineWidth = 2.6 * S; x.beginPath(); x.arc(cxI, cyI, 8 * S, 0, Math.PI * 2); x.stroke(); }
    else { x.strokeStyle = "#54D5B9"; x.lineWidth = 2.6 * S; x.strokeRect(cxI - 8 * S, cyI - 8 * S, 16 * S, 16 * S); }
    x.fillStyle = i ? "#BCBCBC" : "#EEEEEE"; x.fillText(`${label} ${v}`, tX + 9 * S + 31 * S + 10 * S, rowY + 1 * S);
    if (!i) { x.fillStyle = "#737373"; x.fillRect(tX, rowY + rowH + 14 * S, w, 2 * S); }
    tX += w + gapX; });
  y += (28 * 1.2 + 28 + 2) * S + 24 * S;
  // command
  x.fillStyle = "#1C1C1C"; x.beginPath(); x.roundRect(X0, y, contentW, cmdH, 17 * S); x.fill();
  x.fillStyle = "#DEDEDE"; x.font = F(400, 28); if ("letterSpacing" in x) x.letterSpacing = `${-0.5 * S}px`;
  x.fillText(`check yours → ${url}`.slice(0, 44), X0 + 20 * S, y + 24 * S + 2 * S);
  if ("letterSpacing" in x) x.letterSpacing = "0px";
  x.save(); x.translate(X0 + contentW - 20 * S - 30 * S, y + (cmdH - 30 * S) / 2); x.scale(30 * S / 24, 30 * S / 24);
  x.strokeStyle = "#C7C7C7"; x.lineWidth = 1.3; x.stroke(new Path2D("M6 7h10a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3v-8a3 3 0 0 1 3-3z".replace("M6 7h10a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3v-8a3 3 0 0 1 3-3z", "M6 7h7a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3v-8a3 3 0 0 1 3-3z")));
  x.stroke(new Path2D("M8 7V5a3 3 0 0 1 3-3h7a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3h-2")); x.restore();
  // credit in the bottom padding
  x.font = F(400, 20); x.fillStyle = "#6F6F6F"; const cr = "App Transparency Map  ·  Semantic search by HobbyLM-Embed";
  x.fillText(cr, (W - x.measureText(cr).width) / 2, y + cmdH + 24 * S);
  x.textBaseline = "alphabetic";
  return c;
}
'''
s = s[:a] + new + s[b:]
p.write_text(s)
t = R / "site2/_tests.html"; h = t.read_text()
h = h.replace('''T("U41. 'Make my card' builds a 1080x1350 image and opens it", !$("#cardModal").hidden && ci.naturalWidth===1080 && ci.naturalHeight===1350 && ci.src.length>50000''',
              '''T("U41. 'Make my card' builds a 1080-wide card image and opens it", !$("#cardModal").hidden && ci.naturalWidth===1080 && ci.naturalHeight>=1350 && ci.naturalHeight<=1800 && ci.src.length>50000''')
t.write_text(h)
print("ATM-UI-022 applied")
