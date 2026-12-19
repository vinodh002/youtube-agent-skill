# YouTube Channel Growth Playbook

A system you run every week. It is built from the 11 `/yt-*` skills installed in Claude Code.
Each step names the command that does the work for you.

> **What Claude does and what you do.** Claude writes the scripts, titles, thumbnail briefs,
> descriptions, chapters, Shorts cuts, comment replies and weekly plans. **You** record the video,
> upload it and press publish. Nothing here posts to YouTube by itself.

---

## 1. The weekly loop (about 1 hour of Claude time)

| Day | What happens | Command | Your job |
| --- | --- | --- | --- |
| Mon | Plan the week: 1 main video, 1 cheap video, 3 Shorts | `/yt-plan` | Say how many hours you have |
| Mon | Find what is working in your niche right now | `/yt-viral` | Name 3–5 channels like yours |
| Tue | Script the main video: 5 hooks, scored, full script | `/yt-script` | Record it |
| Wed | Title + thumbnail as one pair | `/yt-package` | Make the thumbnail |
| Wed | Cut list from the raw recording's transcript | `/yt-edit` | Apply the cuts |
| Thu | Description, tags, chapters | `/yt-seo`, `/yt-chapters` | Paste into Studio |
| Thu | **Publish the main video** | — | Upload |
| Thu–Fri | Reply to comments in the first 2 hours | `/yt-comment` | Paste the comments in |
| Fri–Sun | 3 Shorts cut from the main video | `/yt-shorts` | Cut and upload |
| Sun | Why did people leave? Read the retention export | `/yt-retention` | Download the CSV from Studio |
| Every 30 days | Whole-channel check, ending in ONE fix | `/yt-audit` | Paste your last 10 titles |

**Rhythm beats volume.** Three uploads a week, every week, beats seven uploads one week and
nothing the next month. If a week goes wrong, drop the cheap video first, then the Shorts. Never
drop the main video.

---

## 2. What actually moves views and subscribers

In order of impact:

1. **Packaging (title + thumbnail).** If nobody clicks, nothing else matters. Fix this first.
2. **The first 15 seconds.** Most channels lose most viewers here. It is a script problem, not
   an editing problem.
3. **Consistency.** The same day, the same kind of video, for months.
4. **Shorts from long videos.** These bring cheap new viewers into the long videos.
5. **Comments in the first hours.** Replies turn a video into a conversation that other viewers read.
6. **SEO / tags.** Smallest lever. It matters only for evergreen "how to" videos. Do not spend
   time on tags.

---

## 3. Packaging rules (checked by `/yt-package`)

- Title **under 60 characters** (desktop cut), subject inside the first **40** (mobile feed).
- **Thumbnail text: 3 words maximum.** It must NOT repeat the title. Different words, same promise.
- A **number, a name or a date** beats any adjective.
- At most **2 ALL-CAPS words** in a title, or it reads as spam.
- Write 10 titles, keep the best 2. Never publish your first idea.

Check any title yourself:

```powershell
python $HOME\.claude\skills\yt-package\title.py --title "Your title here" --thumb "THREE WORDS"
```

---

## 4. The first 15 seconds (checked by `/yt-script`)

The opening has three jobs:

1. **Confirm the click.** Say what the title promised in the first sentence.
2. **Open a question** the viewer cannot close without watching.
3. **Prove the payoff exists.** Show or name the thing you will deliver.

Never open with your name, a channel intro, "before we start" or a subscribe request. Those cause
the drop at 0:30.

Score any opening line:

```powershell
python $HOME\.claude\skills\yt-script\hookscore.py --hook "your opening line"
```

### The 21 hook formulas (pick one per video)

| Formula | Shape | Example |
| --- | --- | --- |
| The Statistic | A surprising number, then what it means | "97% of channels quit before video 30. Here's what the rest do." |
| Someone Else's Result | A named person's outcome, then how | "This channel went from 400 to 200k on one format. I mapped it." |
| The Mistake | The error the viewer is making right now | "Your first 30 seconds are why nobody finishes your videos." |
| Contrarian Flip | Common advice, then reject it | "Everyone says post daily. I posted weekly and grew faster." |
| The Reveal | Promise to show a specific thing, then show it early | "I'm going to show you the exact file, on screen." |
| The Superlative | The best / fastest / only, and what it beat | "The fastest way to turn one video into thirty Shorts." |
| The Clock | Payoff inside a set time | "In six minutes you'll have your next title and script." |
| I Tried It | Your own experiment, with a real cost | "I did X for 30 days. Here's what happened." |
| The Question | The exact question viewers search | "Why do your videos die at 30 seconds?" |
| Before and After | Two states, one cut (needs visuals) | "This was my thumbnail. This is it now." |
| The Teardown | Take a real thing apart | "I pulled the 9 most-viewed videos this month and broke them down." |
| The Stack | Two named tools, one outcome | "Tool A plus Tool B gives you X in one step." |
| The Warning | A cost the viewer is about to pay | "Don't upload another video until you check this." |
| The List | A counted set, count in line one | "7 things I'd do differently starting today." |
| The Receipt | Show proof first, explain second | "This is my analytics page. Here's why this one won." |
| The Insider | Info from inside a system | "YouTube shows you this report. Almost nobody opens it." |
| The Impossible Claim | Sounds untrue, then prove it fast | "You can do X without ever opening Y." |
| The Comparison | Two options, one loser named | "I made the same video three ways. One won." |
| The Origin | Where a result came from (use once) | "Every video here starts in the same file. Here it is." |
| The Deadline | Something changes on a real date | "This stops working this month. Here's what replaces it." |
| The Direct Address | Name the exact viewer in 6 words | "If you have under 1,000 subs, watch this first." |

**Rule:** never use a number you cannot prove. If you don't have the figure, pick a different formula.

---

## 5. Script shape (every long video)

| Part | Time | What it does |
| --- | --- | --- |
| Hook | 0:00–0:15 | Confirm the title, open a question, prove the payoff |
| Turn | 0:15–0:45 | One sentence: what this video will do. Then start doing it |
| Body | middle | One idea per section. Write what is **ON SCREEN** for each section |
| Payoff | near end | Deliver what the hook promised, and say that you're delivering it |
| Close | last 15 s | **One** request: subscribe *or* watch the next video *or* comment. Not all three |

At 150 words a minute: a 1,200-word script is about 8 minutes.

---

## 6. Upload checklist (copy for every video)

```
[ ] Title under 60 chars, subject in first 40        (/yt-package)
[ ] Thumbnail: max 3 words, different from title, readable at phone size
[ ] First 15 seconds scored, no intro                (/yt-script)
[ ] Dead air and retakes cut                         (/yt-edit)
[ ] Description: first 2 lines say what the viewer gets, in the words they'd search  (/yt-seo)
[ ] Chapters start at 00:00, 3 or more, each 10 s+   (/yt-chapters)
[ ] Max 15 tags (spellings, tool names, short forms only)
[ ] End screen points to ONE next video
[ ] Pinned comment = the question most viewers will have
[ ] Publish on your best day (YouTube Studio > Analytics > Audience > "When your viewers are on YouTube")
[ ] Reply to comments within the first 2 hours       (/yt-comment)
[ ] 3 Shorts cut from this video for the next days   (/yt-shorts)
```

---

## 7. Description template

```
[Line 1: what the viewer gets, using the words they'd search]
[Line 2: the result or the resource, plus the link if there is one]

CHAPTERS
00:00 [promise of section 1]
0X:XX [promise of section 2]
0X:XX [promise of section 3]

[2–4 lines: what's covered, who it's for, what it assumes they already know]
```

---

## 8. Shorts rules (`/yt-shorts`)

- 20–55 seconds, taken from the long video.
- It must make sense **without** the long video. The first line cannot depend on earlier context.
- Write a **new first line** for the Short, and score it with `hookscore.py`.
- On-screen text in the first 2 seconds, using different words from what you say.
- End on a line that loops back to the start.

---

## 9. Comment routine (`/yt-comment`)

Sort comments into 4 groups before replying:

1. **Questions.** Answer them. Repeated questions are your next video ideas.
2. **Corrections.** If they're right, say so and thank them.
3. **Praise.** Reply to a few, briefly, mentioning something specific they said.
4. **Bait.** Ignore it. Never write a comeback.

Keep replies under 30 words, and answer in the first sentence. Pin the question most viewers share,
not the nicest comment.

---

## 10. Retention review (`/yt-retention`, every Sunday)

Download the file: **Studio → video → Analytics → Engagement → Audience retention → download icon.**

- **Hook leak:** more than 25% gone by 0:30 → rewrite the first 15 seconds next time.
- **Cliff:** a sharp drop at one moment → see what was said there (topic change, long setup, sponsor read).
- **Slide:** a steady loss through the middle → cut harder; this is pacing.
- If the hook and the middle are both fine but views are low → the problem is **packaging**. Go to `/yt-package`.

Fix **one** thing per week. Not five.

---

## 11. First 30 days

| Week | Focus | Goal |
| --- | --- | --- |
| 1 | Fill in `voice.md`, run `/yt-audit` on your last 10 videos | Find the ONE biggest fix |
| 1 | Run `/yt-viral` on 3–5 channels in your niche | Find 5 formats that are working now |
| 2 | First full loop: plan → script → package → publish → Shorts | Ship on schedule |
| 3 | Second loop, plus repackage your best old video (new title + thumbnail) | Test whether packaging was the problem |
| 4 | Third loop, plus first retention review across 3 videos | Find your typical drop point |
| End | `/yt-audit` again | Compare with week 1 and pick the next ONE fix |

---

## 12. Things Claude needs from you (one time)

To make this specific to your channel, paste these into chat whenever you're ready:

1. **Your channel link**, or your last 10 video titles
2. **Transcripts of 3 videos**, so Claude writes in your voice (saved to `~/.claude/youtube/voice.md`)
3. **Hours per week** you can spend on videos
4. **3–5 channels** in your niche that you'd like to be like
5. **A retention CSV** from your most recent video

With those, every command above writes for your channel instead of a generic one.
