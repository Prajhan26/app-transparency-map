"""ATM-UI-012: highlight the scary words in the slider card headlines."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "site2/index.html"; s = p.read_text()
HL = {
 'big:"Says it can read your app list. Even when the app is closed."': '["your app list","Even when the app is closed"]',
 'big:"Says it watches your app list to build your credit profile."': '["watches your app list","your credit profile"]',
 'big:"Says it sends your app list to its servers."': '["sends your app list to its servers"]',
 'big:"A cricket game’s policy covers your camera, your bank details and your app list."': '["your camera","your bank details","your app list"]',
 'big:"A cricket app asks Android for your camera, microphone and location."': '["camera, microphone and location"]',
 'big:"Delete your account. They can keep a backup for 3 years."': '["keep a backup for 3 years"]',
}
for k, v in HL.items():
    assert k in s, k
    s = s.replace(k, f'{k}, bh:{v}', 1)
old = '<span class="big">${esc(f.big)}</span>'
assert old in s
s = s.replace(old, '<span class="big">${(f.bh || []).reduce((t, h) => t.replace(esc(h), `<mark class="bigmark">${esc(h)}</mark>`), esc(f.big))}</span>', 1)
css = '''
/* ATM-UI-012 headline highlighter */
mark.bigmark{color:inherit;background:linear-gradient(180deg,transparent 52%,rgba(43,68,255,.22) 52%,rgba(43,68,255,.22) 92%,transparent 92%);
  padding:0 .06em;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.fact.active mark.bigmark{background:linear-gradient(180deg,transparent 48%,rgba(43,68,255,.32) 48%,rgba(43,68,255,.32) 94%,transparent 94%)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) mark.bigmark{background:linear-gradient(180deg,transparent 50%,rgba(125,141,255,.35) 50%,rgba(125,141,255,.35) 94%,transparent 94%)}}
:root[data-theme="dark"] mark.bigmark{background:linear-gradient(180deg,transparent 50%,rgba(125,141,255,.35) 50%,rgba(125,141,255,.35) 94%,transparent 94%)}
'''
s = s.replace("</style>", css + "</style>", 1)
p.write_text(s); print("ATM-UI-012 applied")
