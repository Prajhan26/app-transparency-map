"""ATM-UI-005: opening polish — dictionary card, bigger kicker, tighter headline, bigger HobbyLM pill."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()

# serif for the dictionary card
s = s.replace("family=Geist:wght@300;400;500;600&family=Geist+Mono:wght@400;500&display=swap",
              "family=Geist:wght@300;400;500;600&family=Geist+Mono:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap", 1)

old = s[s.index('  <div class="kicker mono">Before you tapped “I agree”</div>'):s.index('  <p class="punch">')]
new = '''  <div class="hero-grid">
    <div>
      <div class="kicker2">Before you tapped <span class="agree">“I agree”</span></div>
      <h1>They told you one thing. <span class="hl">Their app asks for more.</span></h1>
    </div>
    <figure class="dict" aria-label="Dictionary card: I agree">
      <div class="dict-word">I agree</div>
      <div class="dict-pos">(v.)</div>
      <p class="dict-def">Two words you say to thousands of pages you will never read.</p>
      <div class="dict-foot">99 privacy policies · 21,949 sentences · read for you below</div>
    </figure>
  </div>
'''
s = s.replace(old, new, 1)

# header pill
s = s.replace('<span class="mono">Read by <a class="hlm"', '<span class="readby">Semantic search by <a class="hlm"', 1)

css = '''
/* ATM-UI-005 opening polish */
.hero-grid{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(260px,1fr);gap:44px;align-items:end;margin-top:56px}
@media(max-width:900px){.hero-grid{grid-template-columns:1fr;gap:28px}}
.kicker2{font-size:clamp(20px,2.2vw,28px);font-weight:500;letter-spacing:-.02em;color:var(--ink2)}
.kicker2 .agree{color:var(--ink);background:var(--ink);color:var(--paper);padding:.02em .32em .08em;border-radius:6px;white-space:nowrap}
.hero-grid h1{margin-top:14px;letter-spacing:-.058em;line-height:.86;max-width:none}
.dict{margin:0;background:#fff;color:#141414;border-radius:18px;padding:30px 30px 22px;box-shadow:0 1px 0 rgba(0,0,0,.04),0 18px 40px -18px rgba(0,0,0,.25);transform:rotate(1.2deg);border:1px solid #e7e4dc}
.dict-word{font-family:"Newsreader",Georgia,serif;font-weight:500;font-size:clamp(46px,4.6vw,64px);line-height:1;letter-spacing:-.02em}
.dict-pos{font-family:"Newsreader",Georgia,serif;font-style:italic;font-size:20px;color:#555;margin-top:6px}
.dict-def{font-family:"Newsreader",Georgia,serif;font-size:clamp(20px,1.9vw,25px);line-height:1.3;margin:14px 0 0}
.dict-foot{margin-top:22px;padding-top:12px;border-top:1px solid #e7e4dc;font-family:var(--mono);font-size:10.5px;letter-spacing:.04em;text-transform:uppercase;color:#777}
@media (prefers-reduced-motion:no-preference){.dict{transition:transform .25s}.dict:hover{transform:rotate(0deg) translateY(-2px)}}
.readby{font-size:14px;font-weight:500;color:var(--ink2)}
.readby a.hlm{font-size:15px;padding:.18em .5em;border-radius:6px}
'''
s = s.replace("</style>", css + "</style>", 1)
# keep the figure numbers live
s = s.replace("  document.querySelectorAll('.bw-p')",
              "  { const f = document.querySelector('.dict-foot'); if (f) f.textContent = `${apps.length} privacy policies · ${D.meta.embed_proof.sentences_read.toLocaleString('en-IN')} sentences · read for you below`; }\n  document.querySelectorAll('.bw-p')", 1)
p.write_text(s)
print("ATM-UI-005 applied")
