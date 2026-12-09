Scripts for the group-chat-wrapped-3d skill. Python 3.9+ standard library only (run with `python3 -I`), plus
ffmpeg for voice.py and Node with Playwright for check.js. Each script prints its usage when run with no arguments.

find_chat.py   locate the group chat in an Instagram export (zip or folder)
fetch_posts.py look up every shared post with ScrapeCreators (SC_KEY), resumable
topics.py      batch posts for topic tagging, merge the results
stats.py       crunch everything into data.json
posts.py       pick the real posts the phone shows per scene, from a small JSON spec
voice.py       record the narrator with ElevenLabs (EL_KEY), with per-word timings
build.py       inject timings and posts, validate, write site/ and site.zip
check.js       headless smoke test with screenshots
wlib.py        shared loader: wlib.load(thread, cache, topics, tz) for your own one-off analysis
