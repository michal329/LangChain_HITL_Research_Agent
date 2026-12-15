# סרטון קצר: סוכן המחקר מקצה לקצה

סרטון של כ-8.5 דקות בעברית פשוטה, עם קריינות בקול עברי ניורוני (edge-tts, `he-IL-HilaNeural`).

| קובץ | תפקיד |
|---|---|
| `script.py` | התסריט: סצנות, ובכל אחת משפטים |
| `make_audio.py` | מקריא כל משפט, כותב `narration.m4a` ו-`timeline.json` (מתי מתחיל כל משפט) |
| `stage.html` | הסצנות המונפשות; `seek(t)` מצייר את הרגע t |
| `build_stage.py` | מכניס את הגופנים ואת ה-timeline ל-`stage.built.html` |
| `render.js` | מצלם כל פריים עם Playwright ומקודד ב-ffmpeg |
| `make_video.sh` | מחבר תמונה, קול וכתוביות ל-`video.mp4` |
| `build_page.py` | בונה את דף הצפייה `index.html` |

```bash
pip install edge-tts
python make_audio.py
python build_stage.py
node render.js 24 4
./make_video.sh
python build_page.py
```
