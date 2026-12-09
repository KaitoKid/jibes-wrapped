# Finding the show in the data

A good Wrapped is about 25 true, specific, slightly rude observations, each pinned on a person or on the whole
group. `stats.py` gives you the raw material; this file maps it to scenes and says how to choose.

## How to choose

- **Look for the extreme, then check it is real.** The top of a leaderboard is only funny if the gap is clear or
  the denominator is fair. Prefer rates to raw counts when one person simply sends more of everything ("1 in 14 of
  Theo's posts had already been sent" beats "Maya reposted 16", because Maya posts five times as much).
- **Specific beats general.** "117 hot dog posts" beats "food is the top category". After reading `topics`, name
  the running jokes and count them with `--theme`.
- **One idea per scene.** The hook line carries one number; side facts go on the card.
- **Everyone gets a turn.** Draft the lineup, then tally stars per person and rebalance. If someone only wins
  unflattering awards, find them a flattering one. The quietest member gets the cameo.
- **Order for rhythm**: alternate person awards with whole-group scenes, heavy numbers with silly ones, and put
  the content scenes (topics, eras, map, creators) early, since they explain the chat to an outsider.
- Aim for 20 to 32 scenes. A small or quiet chat supports fewer; do not pad.

## Field guide: data.json to scenes

Each row names the bundled set that stages that idea (see `sets.md`). Sets marked * are tied to one chat's content
and are there as worked examples; build a new set for this chat's own obsessions.

| Idea | Fields | Set |
|---|---|---|
| Opening: totals for the whole chat | `totals` | `rule` |
| Lore: every reel sent is one huss | - | `lore1`, `lore2` |
| Who sends the most; bursts (4 or more posts, each within 3 minutes of the last; each entry is count, who, when, minutes it took, topics) | `person.*.shares`, `bursts`, `bursts_by` | `firehose` |
| What gets sent: top recurring subjects | `topics`, `themes`, `categories` | `topics` * |
| Each person's signature genre (lift over the group) | `person.*.signature` | `genres` |
| The year month by month | `month_topics`, `months` | `eras` |
| Hours of reels, typical length, longest reel, total plays | `hours_of_reels`, `median_reel_seconds`, `longest_reel`, `total_plays` | `cinema` |
| One person owns a running joke | `themes.<name>.by` | `hotdog` * |
| Creators: how many, who gets sent again and again | `totals.creators`, `creators`, `creators_seen_once` | `creators` |
| Places and brands that keep coming up | `places` | `map` |
| Hit rate: share of someone's posts that get a reaction | `person.*.hit_rate` | `shooter` |
| Most reactions given; who reacts to whom | `person.*.reactions_given`, `superfans` | `hype` |
| The chat's emoji; who owns the odd ones | `emoji`, `emoji_owner`, `emoji_by_person` | `hearts` |
| The reaction ceiling: most-reacted posts | `reactions_per_share`, `most_reacted_shares` | `loved` |
| Hardest to impress | `person.*.reactions_given`, `reacts_to_pct_of_others` | `tough` |
| Sends what was already sent | `reposts` (use `share_of_own` for a fair rate) | `repost` |
| The same post sent by several people | `sent_more_than_once` | `encore` |
| Most words; first to reply | `person.*.words`, `first_replier` | `crier` |
| Each person's word | `catchphrases`, `slang_by_person`, `repeated_messages` | `catch` |
| The post that started the longest conversation; line of the year | `conversation_starters`, `most_reacted_texts` | `sparks` |
| Posts during work hours | `person.*.work_hours_pct` | `clock` |
| Busiest hour and busiest day | `hours`, `busiest_days`, `busiest_day_text` | `rush` |
| Sends things the day they are posted | `person.*.same_day_pct`, `freshness` | `trend` |
| Night owl | `person.*.late_night_pct`, `late_night_shares` | `night` |
| Posts that got no reaction and no reply | `person.*.ghosted` | `void` |
| Most mentioned by name | `name_mentions` | `main` |
| Most-played find vs most obscure find | `most_played`, `least_played` | `range` |
| The biggest reels and how little the chat cared | `most_played` + reactions | `hits` |
| The member who barely appears | `person.*.messages` | `cameo` |
| A group win: active days, longest silence | `totals.active_days`, `span_days`, `longest_silence_h` | `win` |
| Credits: every award by person | your lineup | `credits` |

Things worth computing yourself when the chat suggests them: inside jokes that appear as repeated messages,
streaks, who goes quiet in which month, pairs who reply to each other, a single legendary day.

## Checking numbers

- `data.json` counts every send; "unique posts" counts each post once. Say which one a card means.
- A `--theme` count is only as good as its pattern. Read `themes.<name>.examples` and the matching topic strings:
  a word that also appears in a creator's name or an unrelated meme inflates the count. Settle on one pattern per
  theme and use its number everywhere.
- People are named by first name, made unique with a last initial when two share one. Use the names exactly as
  `stats.py` prints them.
- Play counts, lengths and creators come from the post lookups, so they cover only posts that still exist. Say
  "of the posts still up" if a claim depends on it.
- When a card's number and the narration disagree, the narration is what people remember. Diff them.
