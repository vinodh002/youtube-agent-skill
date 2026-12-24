# "generate": how Claude makes a 7-day set

The user says **generate** (optionally naming a series or topic, e.g. "generate Console Secrets – Nintendo GameCube"). Claude makes the next 7 days and adds them to `VK-FRAMES.html`. That page is the final output.

## 1. Pick the topic: never repeat
- Read `series.json`. If the user named a series or topic, use it. Otherwise take the first `next_topics` entry of the series with the fewest recent episodes, rotating between series.
- Check every planned fact against `used_facts`. Never reuse a fact already there, even in another series.
- If a new series is started, add it to `series.json` with a `cast` of voices that no other series uses.

## 2. The set (updated 23 Dec 2026 after checking the channel's data)
- **7 Shorts, one per day, at 4:00 PM IST** (`--time "4:00 PM IST"`). The channel's views come from Shorts. Long videos got 0–3 views, so only make one if the user asks.
- **Use the dark style** (`"style": "dark"` in the video JSON). The channel's best Shorts (1,100–1,240 views) are dark, full-screen and fast. The bright purple card style got 1–27 views.
- **Pacing:** 7–9 scenes of about 3–5 s each. The hook goes in the first scene, and the asker voice comes in by scene 2.
- **Never repeat a topic.** Check `channel_history` in `series.json` as well as `used_facts`. The channel already covered many topics before Claude, and redoing them flopped.
- For a white object on a white background, add `"framed": true` to the scene (the cutout fails on white).
- **Schedule:** start the day after the last date already on the page.

## 3. Voices: use both voices in every video
- Put the series `cast` into each video JSON: `"cast": {"narrator": "...", "asker": "..."}`.
- **asker** voices the hook question and the viewer-style doubts ("Wait, why…?", "Everyone said… right?"). **narrator** gives the answers and facts. Aim for 2–3 asker lines per Short and 4–6 per main video.
- Per-scene `"voice": "asker"` (or a full voice name) and `"rate"` override the defaults.

## 4. Make it
1. Fact-check every claim with WebSearch. Never invent numbers. Leave out anything disputed, or call it a myth.
2. Photos come from Wikimedia Commons: public domain (Evan-Amos) or CC BY / CC BY-SA. Add each one to `assets/images/CREDITS.md` and credit it in the description.
3. Write `videos/longN.json` and `videos/shortN.json`, each with an `upload` block: title, description, tags, and `first_comment` on the main video.
4. Render: `cd pipeline; python make_video.py ../videos/X.json`.
   - Make the thumbnail with `python make_thumb.py <photo> "LINE1" "LINE2" ../output/<id>/thumbnail.png <inset>`.
   - The thumbnail words must be true and must not repeat the title.
5. Look at frames from each video and at the thumbnail.
6. Add the new facts to `used_facts` in `series.json`.
7. Package the set and rebuild the page: `python -X utf8 make_batch.py <YYYY-MM-DD-topic> <first-date> --series <id> --topic "<topic>" longN shortA ...`. This records the episode and removes the topic from `next_topics`.
8. Tell the user to open `vkframes/VK-FRAMES.html` and pick the new set at the top.

## 5. Compilations and pinned dates (added 24 Dec 2026)
- A weekly long video can be a compilation of the last 7 Shorts: write `videos/longN.json` with `"format": "long"`, `"compilation": ["short12", ...]` and `{chapters}` in the description, then run `python make_compilation.py ../videos/longN.json` and `make_thumb.py` for its thumbnail.
- In `make_batch.py`, a spec like `long4@2027-01-03@7:00 PM IST` pins that video to a date and time without using up a day slot.
- Uploading through YouTube Studio in the browser: the page can `fetch()` the mp4 from the GitHub Pages URL and put it into the file input, so full-size files work (the browser tool's own upload is capped at 10 MB). Push first.
