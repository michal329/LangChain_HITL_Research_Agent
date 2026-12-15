"""Speaks every scene with a Hebrew neural voice (edge-tts) and writes
audio/<scene>.mp3 plus timeline.json: where each scene and sentence starts.
Needs network access to speech.platform.bing.com.

    python make_audio.py [--voice he-IL-HilaNeural]
"""
import asyncio, json, pathlib, re, subprocess, sys, os
import edge_tts
from script import SCENES

HERE = pathlib.Path(__file__).resolve().parent
VOICE = sys.argv[sys.argv.index("--voice") + 1] if "--voice" in sys.argv else "he-IL-HilaNeural"
GAP = 0.45      # silence after each sentence
TAIL = 0.9      # extra silence at the end of a scene


def spoken(s):  # what the voice reads: code names without underscores or ".py"
    s = s.replace("_", " ").replace(".py", " פּאי")
    return s


async def say(text, path):
    kw = {}
    if os.environ.get("HTTPS_PROXY"):
        kw["proxy"] = os.environ["HTTPS_PROXY"]
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text, VOICE, rate="+4%", **kw).save(str(path))
            return
        except Exception as exc:  # flaky network: retry
            print("retry", path.name, exc)
            await asyncio.sleep(2 + attempt * 3)
    raise RuntimeError(f"TTS failed for {path}")


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


async def main():
    adir = HERE / "audio"; adir.mkdir(exist_ok=True)
    timeline, t, parts = [], 0.0, []
    for sid, title, sents in SCENES:
        cues = []
        for i, s in enumerate(sents):
            p = adir / f"{sid}_{i}.mp3"
            if not p.exists() or p.stat().st_size == 0:
                await say(spoken(s), p)
            d = dur(p)
            cues.append({"t": round(t, 3), "d": round(d, 3), "text": s})
            parts.append((p, d))
            t += d + GAP
            parts.append(("gap", GAP))
        t += TAIL; parts.append(("gap", TAIL))
        timeline.append({"id": sid, "title": title, "start": cues[0]["t"], "end": round(t, 3), "cues": cues})
    (HERE / "timeline.json").write_text(json.dumps({"voice": VOICE, "total": round(t, 3), "scenes": timeline}, ensure_ascii=False, indent=1), encoding="utf-8")
    # one narration track: sentences with exact silences between them
    inputs, filt = [], []
    for i, (p, d) in enumerate(parts):
        if p == "gap":
            inputs += ["-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=24000:cl=mono"]
        else:
            inputs += ["-i", str(p)]
        filt.append(f"[{i}:a]aresample=24000,aformat=channel_layouts=mono[a{i}]")
    filt.append("".join(f"[a{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]",
                    "-c:a", "aac", "-b:a", "80k", str(HERE / "narration.m4a")], check=True)
    print(f"{len(timeline)} scenes, {t/60:.1f} min, narration.m4a written")


asyncio.run(main())
