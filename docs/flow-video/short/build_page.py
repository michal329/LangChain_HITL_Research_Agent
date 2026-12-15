"""Writes index.html (the viewing page) from page.template.html and timeline.json."""
import pathlib
H = pathlib.Path(__file__).resolve().parent
html = (H / "page.template.html").read_text(encoding="utf-8").replace("/*__TL__*/null", (H / "timeline.json").read_text(encoding="utf-8"))
(H / "index.html").write_text(html, encoding="utf-8")
