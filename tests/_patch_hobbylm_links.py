"""Every 'HobbyLM-Embed' mention -> lime-highlighted link to Hugging Face; add a 'Built with' credit block."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
HF = "https://huggingface.co/harims95/hobbylm-embed-140m"
PYPI = "https://pypi.org/project/langchain-hobbylm/"
GH = "https://github.com/fuellabs-ai/hobbylm-embed-140m"
L = f'<a class="hlm" href="{HF}" target="_blank" rel="noopener">HobbyLM-Embed</a>'

p = R / "site2/index.html"; s = p.read_text()
s = s.replace('<span class="mono">Read by HobbyLM-Embed</span>', f'<span class="mono">Read by {L}</span>', 1)
s = s.replace("HobbyLM-Embed sorted all of them by meaning", f"{L} sorted all of them by meaning", 1)

credit = f'''
  <section id="built-with" class="bw">
    <div class="bw-in">
      <div class="mono bw-k">Built with</div>
      <h2 class="bw-h">{L}</h2>
      <p class="bw-p">A small open-weight English embedding model from Fuel Labs. It read all {{SENT}} sentences of these privacy policies on a laptop and found the ones that matter, including wording a keyword search would miss.</p>
      <div class="bw-links">
        <a class="bw-btn" href="{HF}" target="_blank" rel="noopener"><b>Hugging Face</b><span>harims95/hobbylm-embed-140m</span></a>
        <a class="bw-btn" href="{PYPI}" target="_blank" rel="noopener"><b>LangChain</b><span>pip install langchain-hobbylm</span></a>
        <a class="bw-btn" href="{GH}" target="_blank" rel="noopener"><b>GitHub</b><span>fuellabs-ai/hobbylm-embed-140m</span></a>
      </div>
      <pre class="bw-code"><code>pip install langchain-hobbylm</code></pre>
    </div>
  </section>
'''
s = s.replace("\n  <footer>", credit + "\n  <footer>", 1)

css = '''
/* HobbyLM-Embed mentions: lime highlighter link */
a.hlm{color:#111;text-decoration:none;font-weight:500;padding:0 .18em;margin:0 -.04em;border-radius:3px;
  background:linear-gradient(104deg,rgba(198,255,46,0) .6%,#C6FF2E 2.2%,#D4FF5C 96%,rgba(198,255,46,0) 98.6%);
  box-decoration-break:clone;-webkit-box-decoration-break:clone;transition:background-size .2s}
a.hlm:hover{background:#B5F000;text-decoration:underline;text-underline-offset:2px}
.mono a.hlm{font-family:var(--mono)}
.bw{padding:110px 0 0}
.bw-in{border:1px solid var(--ink);border-radius:20px;padding:34px 30px;background:var(--card);position:relative;overflow:hidden}
.bw-in::after{content:"";position:absolute;right:-60px;top:-60px;width:220px;height:220px;border-radius:50%;background:#C6FF2E;opacity:.35;filter:blur(30px)}
.bw-k{position:relative}
.bw-h{position:relative;font-size:clamp(40px,6vw,76px);font-weight:500;letter-spacing:-.04em;margin:10px 0 0;line-height:1}
.bw-h a.hlm{font-weight:500}
.bw-p{position:relative;max-width:58ch;font-size:17px;color:var(--ink2);margin:18px 0 0}
.bw-links{position:relative;display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:26px}
.bw-btn{display:flex;flex-direction:column;gap:4px;padding:16px 18px;border:1px solid var(--line);border-radius:14px;text-decoration:none;color:var(--ink);background:var(--paper)}
.bw-btn b{font-weight:500;font-size:16px} .bw-btn span{font-family:var(--mono);font-size:11px;color:var(--ink2)}
.bw-btn:hover{border-color:var(--ink);box-shadow:inset 0 -4px 0 #C6FF2E}
.bw-code{position:relative;margin:16px 0 0;padding:12px 16px;border-radius:10px;background:var(--dark);color:#C6FF2E;font:13px/1.4 var(--mono);overflow-x:auto}
@media(max-width:700px){.bw-links{grid-template-columns:1fr}}
'''
s = s.replace("</style>", css + "</style>", 1)
# fill sentence count when data loads
s = s.replace("  renderPicker(); renderStatic(); renderFacts(); renderAll();",
              "  document.querySelectorAll('.bw-p').forEach(el => el.innerHTML = el.innerHTML.replace('{SENT}', D.meta.embed_proof.sentences_read.toLocaleString('en-IN')));\n  renderPicker(); renderStatic(); renderFacts(); renderAll();", 1)
p.write_text(s)
print("links:", s.count('class="hlm"'))
