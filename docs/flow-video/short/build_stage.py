"""Inlines timeline.json and the fonts into stage.html -> stage.built.html (used by render.js)."""
import base64, json, pathlib
H = pathlib.Path(__file__).resolve().parent
css = []
for w in (400, 500, 700, 800):
    for sub, rng in (("hebrew", "U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F"), ("latin", "U+0000-00FF,U+2000-206F,U+2190-21FF")):
        b = base64.b64encode((H / f"fonts/rubik-{sub}-{w}-normal.woff2").read_bytes()).decode()
        css.append(f"@font-face{{font-family:R;font-weight:{w};src:url(data:font/woff2;base64,{b}) format('woff2');unicode-range:{rng}}}")
for w, f in ((500, "JetBrainsMono-Medium.ttf"), (700, "JetBrainsMono-Bold.ttf")):
    b = base64.b64encode((H / "fonts" / f).read_bytes()).decode()
    css.append(f"@font-face{{font-family:JB;font-weight:{w};src:url(data:font/ttf;base64,{b}) format('truetype')}}")
html = (H / "stage.html").read_text(encoding="utf-8")
html = html.replace("/*__FONTS__*/", "\n".join(css)).replace("/*__TL__*/null", (H / "timeline.json").read_text(encoding="utf-8"))
(H / "stage.built.html").write_text(html, encoding="utf-8")
print("ok", len(html) // 1024, "KB")
