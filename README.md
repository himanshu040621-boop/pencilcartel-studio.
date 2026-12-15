# Pencil Cartel Studio

Stick-figure money-story videos, rendered on 12 GitHub workers at once.

## Make a video
1. Claude writes `projects/<name>/story.js` (the shots).
2. Put the narration as `projects/<name>/voice.wav`.
3. Run it: **Actions → Render video → Run workflow → type `<name>`**
   (or commit an empty file `projects/<name>/RENDER`).
4. When it finishes (about 5–10 min), download **VIDEO-<name>** from the run page.

Optional `projects/<name>/settings.env`:
```
DUR=650          # seconds (default = voice length; add ~12 s for the end card)
MUSIC_LEVEL=0.10 # music under the voice (0.10–0.20)
```
