"""Writes subtitles.he.vtt from timeline.json (one cue per spoken sentence)."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent
tl = json.loads((H / "timeline.json").read_text(encoding="utf-8"))
f = lambda t: f"{int(t//3600):02}:{int(t%3600//60):02}:{t%60:06.3f}"
out = ["WEBVTT", ""]
for s in tl["scenes"]:
    for c in s["cues"]:
        out += [f"{f(c['t'])} --> {f(c['t'] + c['d'] + 0.3)}", c["text"], ""]
(H / "subtitles.he.vtt").write_text("\n".join(out), encoding="utf-8")
