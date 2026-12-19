# VK Frames: video pipeline and upload board

Automated "gaming secrets" videos for the YouTube channel **VK Frames**.

- **Upload board (live page):** the GitHub Pages site for this repo, which opens `vkframes/VK-FRAMES.html`. Every 7-day set shows the video, thumbnail, and title/description/tags with copy buttons.
- **Make a new set from anywhere:** open this repo in Claude Code on the web (claude.ai/code) and say **"generate"**. Claude follows `vkframes/GENERATE.md`, renders the videos and pushes them, and the page updates.

## Layout
| Path | What |
| --- | --- |
| `vkframes/pipeline/make_video.py` | Script JSON → narrated MP4 with captions (edge-tts + ffmpeg) |
| `vkframes/pipeline/make_thumb.py` | 1280×720 thumbnail |
| `vkframes/pipeline/make_batch.py` | Packages a 7-day set and rebuilds the page |
| `vkframes/pipeline/build_page.py` | Builds `VK-FRAMES.html` |
| `vkframes/videos/` | One JSON script per video |
| `vkframes/series.json` | Series, episodes, topic ideas, facts already used |
| `vkframes/to-upload/` | Finished sets (MP4 + thumbnail + batch.json) |
| `vkframes/assets/` | Free-licence photos (see `images/CREDITS.md`) and the open Anton font (OFL) |

## Run locally
```
pip install -r requirements.txt    # plus ffmpeg on PATH
cd vkframes/pipeline
python make_video.py ../videos/short8.json
```
