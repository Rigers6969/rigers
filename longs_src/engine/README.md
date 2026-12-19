# Long-video engine (16:9 explainers and documentaries)

Makes a finished long video from one `spec.py`: animated diagrams, counters, icons and rebuilt scenes
(drawn with Skia), an AI voice (edge-tts), music and sound effects made in code, subtitles and an
upload sheet. It needs no stock footage and no paid service.

```
python explainer.py ../htp01_costco            # full video -> content/<slug>/final.mp4 + thumbnail, subtitles, UPLOAD.txt
python explainer.py ../htp01_costco --stills   # quick contact sheet: one frame per scene
python explainer.py ../htp01_costco --thumb    # thumbnail only
```

Needs: `pip install skia-python edge-tts numpy` and ffmpeg. Voice lines are cached in `cache/`.

## Files

| File | What it does |
|---|---|
| `explainer.py` | Voice, timing (each scene lasts as long as its narration), frames (4 processes), music, sound effects, loudness (-14 LUFS), subtitles, chapters, upload text |
| `draw.py` | Colours, fonts, text, shapes, arrows, backgrounds (light, dark, old-film "archive") and the basic icons |
| `templates.py` | Explainer scenes: tag, badges, counter, reveal, title, hbars, vbars, icons_row, chapter, cards2, share, flow, statement, people, math, cycle, quote, store, vsgrid, checklist, timeline, carousel, endcard |
| `templates_doc.py` | Documentary scenes: hospital, ward, clinics, portrait, basin, linechart, compare, stampicon, letter, journey, gate |
| `icons_doc.py` | 19th-century and medical icons (hand, basin, doctor, midwife, bell, book, microscope, germ, portrait...) |

## An episode

`<episode>/spec.py` holds `SLUG`, `TITLE`, `CHANNEL`, `VOICE`/`RATE`/`PITCH`, `SCENES`, `UPLOAD`
and an optional `thumbnail(c)`. Each scene is a dict: `kind` (a template), `lines` (the narration)
and the template's own settings. Things appear **on a word** of the narration: `at="billion"`,
`at=("no", 1)` (the 2nd "no"), `at=("eighteen", 0, 1.0)` (1 s after it), or seconds.

Documentary look: `THEME = "archive"`, `FONT_MAP = {"anton": "serif", "xb": "serif_i"}`, `MUSIC = "doc"`.

Fonts: Inter (OFL, `../fonts/Inter-LICENSE.txt`), DM Serif Display (OFL, `../fonts/DMSerif-OFL.txt`), Anton (OFL).
