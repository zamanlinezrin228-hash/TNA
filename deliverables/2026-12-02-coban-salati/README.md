# Çoban salatı — Aşpaz Leyla ilə

A 5-slide, 16:9 animated lesson on making Azerbaijani shepherd's salad. All on-screen text is in Azerbaijani.

| File | What it is |
|---|---|
| `coban-salati.mp4` | The finished video: 1920×1080, 30 fps, 1:59, no audio |
| `TIMING.md` | Storyboard: every animation cue with its start time, plus suggested sound effects |
| `project/` | The editable deck (`deck.json`, `deck.css`, `slides/*.html`). Each slide's speaker notes hold its timing notes. |
| `art.py`, `build.py` | Draw the illustrations and write `project/`, `render/player.html` and `TIMING.md` |
| `render/render.mjs` | Renders the video frame by frame (Playwright with Chromium, plus ffmpeg) |
| `render/snap.mjs` | Saves stills at chosen moments, e.g. `node render/snap.mjs out/ dograma:5,24.9` |

Slide lengths: Giriş 20 s, İnqrediyentlər 25 s, Doğrama 30 s, Sous 25 s, Final 22 s. In the video the slides are joined by a 0.8 s soft wipe.

To change something, edit `build.py` (timings, text) or `art.py` (drawings), then:

```bash
python3 build.py
```

```bash
node render/render.mjs
```

`render.mjs` imports `playwright`, so run it where that package resolves (for example after `npm i playwright` in `render/`).

Fonts: Baloo 2 (headings) and Nunito (text), both under the SIL Open Font License. They are the only rounded Google fonts checked here that contain every Azerbaijani letter (ə, ğ, ı, İ, ş, ç, ö, ü).
