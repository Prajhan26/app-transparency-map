"""ATM-UI-017: simpler share card — one headline + up to 3 big numbers in plain words, zeros dropped."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()
a = s.index("  // title + meta"); b = s.index("  // command bar")
new = r'''  // ATM-UI-017: one headline + plain numbers
  let y = iy + ih + 78;
  x.fillStyle = "#F3F1EC"; x.font = F(500, 52);
  x.fillText(`I checked ${st.n} of my app${st.n === 1 ? "" : "s"}.`, ix, y);
  const rows = [
    [st.other, st.other === 1 ? "says it can see my other apps" : "say they can see my other apps", false],
    [st.gap, st.gap === 1 ? "asks for things it never told me" : "ask for things they never told me", true],
    [st.see, st.see === 1 ? "is built to see every app I have" : "are built to see every app I have", false],
    [st.kept, st.kept === 1 ? "can keep my data after I delete my account" : "can keep my data after I delete my account", false],
  ].filter(r => r[0] > 0).slice(0, 3);
  y += 40;
  if (!rows.length){
    x.fillStyle = "#B9B6AF"; x.font = F(400, 34);
    y = wrap(x, "None of them said anything worrying. Lucky me. Check yours.", ix, y + 40, iw, 46, 3);
  }
  rows.forEach(([v, label, flag], i) => {
    const ry = y + i * 92;
    if (i) { x.strokeStyle = "#2c2c30"; x.lineWidth = 1.5; x.beginPath(); x.moveTo(ix, ry); x.lineTo(ix + iw, ry); x.stroke(); }
    x.fillStyle = flag ? "#9DABFF" : "#F3F1EC"; x.font = F(300, 70); x.fillText(String(v), ix, ry + 72);
    const nw = Math.max(x.measureText(String(v)).width, 46) + 26;
    x.fillStyle = "#DAD7D1"; x.font = F(400, 31); x.fillText((flag ? "🚩 " : "") + label, ix + nw, ry + 62);
  });
'''
s = s[:a] + new + s[b:]
p.write_text(s)
print("ATM-UI-017 applied")
