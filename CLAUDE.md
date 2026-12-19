# VK Frames: YouTube video pipeline

This repo makes faceless "gaming secrets" videos for the YouTube channel VK Frames (@VKFramesOfficial).
The owner never edits or records: Claude writes, voices, renders and packages everything, and the owner uploads from the page.

- **When the user says "generate"**: follow `vkframes/GENERATE.md` exactly. Topics, series and already-used facts are in `vkframes/series.json`; never repeat a fact.
- **The final output** is `vkframes/VK-FRAMES.html`, served on GitHub Pages from this repo. After making a set, commit `vkframes/` (videos, series.json, to-upload/, the page) and push to `main` so the live page updates.
- **Cloud/Linux first run**: `bash setup.sh` (ffmpeg, edge-tts, pillow). Fonts fall back to the bundled open font in `vkframes/assets/fonts/`.
- Only use free-licence photos (Wikimedia Commons public domain / CC BY / CC BY-SA) and credit them. Fact-check every claim. Disclose AI voice in descriptions.
