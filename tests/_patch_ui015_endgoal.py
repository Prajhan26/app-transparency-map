"""ATM-UI-015: 🚩 column right after the app; 'What you can do now' end block."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()
def rep(a, b):
    global s
    assert a in s, a[:80]; s = s.replace(a, b, 1)

# 1) column order: App | 🚩 | told | asks
rep('''<thead><tr><th class="c-app">App</th><th>They told you they can take</th><th>Their app asks your phone for</th><th class="c-gap">🚩 Asks for, but never told you</th></tr></thead>''',
    '''<thead><tr><th class="c-app">App</th><th class="c-gap">🚩 Asks for, but never told you</th><th>They told you they can take</th><th>Their app asks your phone for</th></tr></thead>''')
g0 = s.index('      <td class="c-gap">${g.length || og.length'); g1 = s.index("</td></tr>`;", g0) + len("</td>")
gapcell = s[g0:g1]
s = s[:g0] + s[g1:]
rep('''      <td class="c-told">''', gapcell + '''
      <td class="c-told">''')
rep(".map.cmp td.c-gap{background:var(--accent-wash);min-width:200px}", ".map.cmp td.c-gap{background:var(--accent-wash);min-width:210px;width:24%}")

# 2) end block
end = '''    <div class="act" id="act">
      <h2 class="act-h">What you can do <span class="wfw">right now.</span></h2>
      <div class="act-grid">
        <div class="act-c"><span class="act-n">1</span><b>Switch off what you never agreed to</b>
          <p>On Android: <span class="path">Settings → Apps → the app → Permissions</span>. Turn off contacts, SMS, microphone or location for any app that doesn’t need them. The app keeps working; it asks again if a feature needs it.</p></div>
        <div class="act-c"><span class="act-n">2</span><b>Delete the app, then the account</b>
          <p>Uninstalling stops the app asking your phone for anything. Your account is separate: <span id="actKept">46</span> of these policies say they can keep data after you delete it, so ask them to delete yours too.</p></div>
        <div class="act-c"><span class="act-n">3</span><b>Ask them, in writing</b>
          <p>Every policy lists a privacy or grievance contact. One line works: <q>Why does your app ask for my contacts, and what do you do with them?</q></p></div>
        <div class="act-c share"><span class="act-n">4</span><b>Tell one person</b>
          <p>Most people never read the policy. Send them this page and let them tick their own apps.</p>
          <button class="act-btn" id="actShare">Share this page →</button></div>
      </div>
    </div>
'''
rep('''  </section>

  <section id="built">''', end + '''  </section>

  <section id="built">''')
js = '''
function wireAct(){
  const k = apps.filter(a => a.says.kept_after_delete?.answer === "YES").length; const el = $("#actKept"); if (el) el.textContent = k;
  const b = $("#actShare"); if (!b) return;
  b.onclick = async () => { const url = location.origin + location.pathname, title = "They told you one thing. Their app asks for more.";
    try { if (navigator.share) { await navigator.share({title, url}); return; } } catch (e) { return; }
    try { await navigator.clipboard.writeText(url); b.textContent = "✓ Link copied"; setTimeout(() => b.textContent = "Share this page →", 1600); } catch { prompt("Copy this link:", url); } };
}
'''
rep("function openFromHash(){", js + "function openFromHash(){")
rep("renderAll(); openFromHash();", "renderAll(); wireAct(); openFromHash();")
css = '''
/* ATM-UI-015 end goal */
.act{margin-top:72px;border-top:1px solid var(--ink);padding-top:28px}
.act-h{margin:0;font-weight:500;font-size:clamp(34px,5vw,60px);letter-spacing:-.045em;line-height:1}
.act-h .wfw{background:linear-gradient(180deg,transparent 55%,rgba(43,68,255,.2) 55%,rgba(43,68,255,.2) 92%,transparent 92%);padding:0 .08em}
.act-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:0;margin-top:28px;border-left:1px solid var(--line)}
.act-c{position:relative;padding:14px 18px 20px;border-right:1px solid var(--line);display:flex;flex-direction:column;gap:8px}
.act-c::before{content:"";position:absolute;top:-4px;left:-4px;width:7px;height:7px;border-radius:50%;background:var(--ink)}
.act-n{font-size:56px;font-weight:600;letter-spacing:-.05em;line-height:1;align-self:flex-end}
.act-c b{font-size:18px;font-weight:500;letter-spacing:-.01em;border-top:1px solid var(--line);padding-top:10px}
.act-c p{margin:0;font-size:14px;color:var(--ink2);line-height:1.5}
.act-c q{color:var(--ink);quotes:"“" "”"}
.path{font-family:var(--mono);font-size:12px;color:var(--ink);background:var(--accent-wash);padding:1px 5px;border-radius:4px}
.act-btn{margin-top:auto;align-self:flex-start;border:0;border-radius:999px;background:var(--accent);color:#fff;padding:11px 18px;font-size:14px}
.act-btn:hover{filter:brightness(1.08)}
@media(max-width:900px){.act-grid{grid-template-columns:1fr 1fr}}
@media(max-width:560px){.act-grid{grid-template-columns:1fr}}
'''
s = s.replace("</style>", css + "</style>", 1)
p.write_text(s)

t = R / "site2/_tests.html"; h = t.read_text()
a = '  click($("#none")); await wait(40); click($("#popular .chip"));'
assert a in h
h = h.replace(a, '''  T("U38. 'What you can do right now' shows 4 steps with a share button", $$("#act .act-c").length===4 && !!$("#actShare") && $("#actKept").textContent===String(DD0.apps.filter(a=>a.says.kept_after_delete?.answer==="YES").length), $("#actKept").textContent+" kept");
  T("U39. 🚩 column comes right after the app name", $("#mapt thead th:nth-child(2)")?.textContent.includes("never told you")||$("#mapt")===null);
''' + a, 1)
t.write_text(h)
print("ATM-UI-015 applied")
