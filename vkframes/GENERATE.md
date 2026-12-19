# "generate": how Claude makes a 7-day set

The user says **generate** (optionally naming a series or topic, e.g. "generate Console Secrets – Nintendo GameCube"). Claude makes the next 7 days and adds them to `VK-FRAMES.html`. That page is the final output.

## 1. Pick the topic: never repeat
- Read `series.json`. If the user named a series or topic, use it. Otherwise take the first `next_topics` entry of the series with the fewest recent episodes, rotating between series.
- Check every planned fact against `used_facts`. Never reuse a fact already there, even in another series.
- If a new series is started, add it to `series.json` with a `cast` of voices that no other series uses.

## 2. The set
- **Day 1:** one main video (about 1:30–2:30), with a thumbnail.
- **Days 2–7:** six Shorts (20–40 s). Each one covers a single fact from the same topic and ends with "more on the channel".
- **Schedule:** one per day at 8:00 PM IST, starting the day after the last date already on the page (see `to-upload/*/batch.json` and the scheduled videos in `UPLOAD.md`).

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
