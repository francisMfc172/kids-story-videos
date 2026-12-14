# Daily video pipeline

Channel: the YouTube channel connected through Windsor.ai (account id `199733`).
Owner: Lusayo. All times are **Africa/Lusaka (CAT, UTC+2)**.

Each day produces four videos:

| Video | Format | Voice | Who uploads |
|---|---|---|---|
| Morning kids' story | Normal 16:9 video, 3–5 min | `af_heart`, speed 0.85 | Lusayo, ~06:30 |
| Morning news (top 3 viral) | **YouTube Short**, 1080x1920, under 175 s | `bm_george`, speed 1.0 | Lusayo, ~07:00 |
| Bedtime kids' story | **YouTube Short**, 1080x1920, under 175 s | `af_heart`, speed 0.82 | **Claude, automatically**, public at 18:30 |
| Evening news (top 3 viral) | **YouTube Short**, 1080x1920, under 175 s | `bm_george`, speed 1.0 | Lusayo, ~19:00 |

Windsor.ai's free plan allows **one YouTube upload per day** (resets at midnight Pacific Time), so only the bedtime Short is uploaded automatically. If that upload is refused for the daily limit, send the Short to Lusayo to upload instead.

## Setup (every run starts fresh)

1. Attach the repo with push access (`add_repo francisMfc172/kids-story-videos`, access `push`) and clone it.
2. `sh pipeline/setup.sh` installs the voice engine (Kokoro, downloaded from GitHub), cairo and Pillow.
3. Read `pipeline/LOG.md` so stories and news are not repeated.

## Making a video

Work in a fresh folder per video, e.g. `/home/claude/work/<slug>/`.

1. **Script** → `chunks.json`: a list of `[scene_id, text]`. First item `["title", "<Title>."]`, last item `["end", "..."]`. One to three sentences per chunk so captions stay readable.
2. **Pictures** → a scene file for this video, modelled on `examples/example_story_scenes.py` (kids) or on the `draw()` in `kit_news.py` (news). Import the kit, set the title texts, write a `draw(scene, c)` that handles every scene id in `chunks.json`, then `k.draw = draw` and `k.main()`.
   - Kids kit (`kit_kids.py`): `sky, sun, moon, stars, hills, hilltop, grass_blades, acacia, elephant, giraffe_lying, hippo_head, monkey, butterfly, bubble, zzz, ellipse`. Add new characters (in the same flat, rounded, friendly style) inside the scene file when a story needs them. Keep characters standing at y ≤ 570 so captions never cover them.
   - News kit (`kit_news.py`): `bg, header(num, label), phone, bubble, chart, globe_pin, tiger, leaves, drone, museum, glass, rrect, text`. Draw simple graphics, maps, icons and numbers. **Never** use photos, real people's likenesses, or company logos.
   - Before the full render, draw a few frames (`python3 <scene file> chunks.json frames 0 3 7`), put them on a contact sheet and **look at them**. Fix overlaps first.
3. **Narration**: `python3 pipeline/narrate.py pipeline/tts chunks.json <voice> <speed> audio` (about 1.4× real time; run in the background for long scripts).
4. **Render**: `python3 pipeline/render.py <workdir> <out.mp4>` with environment variables:
   - Morning story: `SCENES=<scene file> MUSIC=pipeline/music_news.py MUSIC_VOL=0.07`
   - Bedtime Short: `SCENES=<scene file> MUSIC=pipeline/music.py MUSIC_VOL=0.13 TIMING=0.8,0.5,0.9,3.0,0.5 VERTICAL_TITLE="<Story title>"`. Must finish under 175 s (keep the story to about 300 words).
   - News Short: `NEWS_DATE="<Weekday, D Month YYYY>" SCENES=<scene file> MUSIC=pipeline/music_news.py MUSIC_VOL=0.10 TIMING=0.5,0.35,0.6,3.0,0.4 TITLE_GAP=0.8 VSTYLE=news VERTICAL_TITLE="Today's Top 3 Viral Stories"`. Must finish under 175 s: keep the script to about 300 words (roughly 90 words per story).
5. Check 3–4 stills from the finished MP4 (`ffmpeg -ss T -i out.mp4 -frames:v 1`) before delivering.
6. Copy the MP4 into `videos/` with a lowercase dashed name (e.g. `2026-12-15-bedtime-<slug>.mp4`), commit and push (`git -c push.negotiate=true push origin main`). Public link: `https://raw.githubusercontent.com/francisMfc172/kids-story-videos/main/videos/<file>`.

## Content rules

**Kids' stories** (made for kids):
- Original stories only. No known characters, brands or songs.
- Gentle, kind, age 3–7. No scary moments, no danger left unresolved.
- Morning story: a cheerful story that walks a child through the day ahead (waking up, washing, breakfast, getting ready, learning, playing, sharing, helping), told through a character's adventure. Ends with "Have a wonderful day!"
- Bedtime story: calm, slow, repetitive, winding down to sleep, about 300 words. Ends with a goodnight.
- Rotate animals, settings and names; many can be set in Africa (savanna, river, village, forest) but not all.

**Viral news** (not made for kids, category 25):
- Three of the most-shared stories of the last 24 hours, **family-safe** (the channel's audience includes children): no graphic violence, killings, disasters with deaths, sexual content or partisan political fights. Tech, animals, science, space, sport moments, records, weird and wonderful, culture.
- **Every fact must appear in at least two reputable outlets** (AP, Reuters, BBC, NPR, Euronews, NBC, CBS, major papers). Search the web; never write facts from memory. Leave out anything not confirmed.
- Evening edition must not repeat the morning edition's stories (check LOG.md).
- List sources by outlet name in the description.

## Upload settings

Bedtime Short (Claude uploads with `youtube_upload_video`):
- `made_for_kids: true`, `privacy_status: private`, `publish_at: <today>T18:30:00+02:00`, `category_id: "1"`
- Title: `<Story title> 🌙 | Bedtime Story for Kids #Shorts`
- Description: 2–3 calm sentences about the story + `#Shorts #bedtimestory #kidsstories`.

News Shorts: title ends with `#Shorts`; description ends with `#Shorts #viralnews #news`.

For the three videos Lusayo uploads, send each MP4 with `SendUserFile`, and give for each one: when to post it, the exact title, description, tags, the audience setting (**"Yes, it's made for kids"** for the morning story, **"No, it's not made for kids"** for news), and category.

## Log

Append one line per video to `LOG.md` and push: date, type, title, characters or news topics.
