# The bundled 3D sets

Each scene picks a set by its `data-id` (or `data-set`). People are filled in from `data-cast`, in slot order.
"Text to edit" is wording baked into the set's code: change it in `SETS.<id>` when you reuse the set.
The example hook line shows the kind of stat the set was built for.

Sets marked (example) were built around one chat's own content. Keep them as patterns, and build new ones for
this chat's obsessions the same way.

| Set | Shows | Slots | Text to edit | Example hook line |
|---|---|---|---|---|
| `rule` | Opening. The whole cast in a row on a court under a scoreboard, all swiping phones. | all (no slots) | `HOME` / `GUEST` (the head count fills in by itself) | In this town, everybody sends reels. HUSS x3 (night) |
| `lore1` | Three people each with a HUSS counter above them that ticks up on every swipe. | s1 s2 s3: the three counters | - | Every time someone sends a reel, their huss goes up by one. (dusk) |
| `lore2` | One person practising swipes alone on the court while the others dance by a speaker. | s1: the one practising. s2-s5: the party | - | One day, everyone was out partying. But not me. I was practicing sending my best reels. HUSS x3 (night) |
| `firehose` | The top sender swiping non-stop, reel cards streaming out, counter racing to the card's headline number. | s1: the top sender | - (the total comes from the card) | Maya sends a reel. Then 1,101 more. HUSS x3 (day) |
| `topics` (example) | Three people dancing by a speaker with emoji bubbles popping, a sign naming the top two subjects. | s1 s2 s3: dancers | `117 HOT DOGS / 53 CHIIKAWA` | You see, it is mostly hot dogs. 117 of them. Then Chiikawa. (dusk) |
| `genres` | Up to six people in a row, each under a sign naming their signature genre. | s1-s6, paired with the six sign texts in order | `NEWS`, `DEALS`, `SPORTS`, `WHOLESOME`, `PLANES`, `POP` | Everybody has a thing. Sam sends the news. (sunset) |
| `eras` (example) | Twelve month columns in a row, lettered by initial, with a floating label calling out each month in turn. | s1 s2: onlookers | `JFMAMJJASOND` | Every month has an era. June was the World Cup. (dusk) |
| `cinema` (example) | An outdoor movie night: a big billboard screen with the headline number, an audience of four. | s1-s4: the audience | `16 HOURS / OF REELS` | Everybody watches every reel. 16 hours of them. (night) |
| `hotdog` (example) | A hot dog stand with a vendor tossing hot dogs to a queue. Example of a set built for one chat's running joke. | s1: the vendor. s2-s4: the queue | `HOT DOGS` | Leo runs the hot dog stand. 50 hot dog posts. (sunset) |
| `creators` (example) | A sign for the most-sent creator, with deal tags flying between two people. | s1: who sends that creator. s2: the receiver | `@thefreebieguy / 32 POSTS`, `FREE`, `DEAL`, `BOGO` | 2,458 creators. Only one gets 32 posts. (day) |
| `map` (example) | Signposts for the top places, two people travelling between them. | s1 s2: the travellers | `JAPAN 96`, `BAY AREA 156`, `HONG KONG 62`, `COSTCO 30` | Everybody posts about home. Then Japan. (day) |
| `shooter` | A basketball shooter sinking shot after shot, scoreboard showing makes and misses. | s1: the shooter (their name and the card's percentage go on the scoreboard automatically) | `MISSES` | Priya shoots. Priya scores. 79 percent. (night) |
| `hype` | A superfan jumping and throwing hearts at another person. | s1: the fan. s2: the one being cheered | - | Nora likes every post. 902 reactions. (day) |
| `hearts` | Reaction emoji raining over two people. | s1: owner of the main emoji. s2: owner of the odd one | - | This town runs on hearts. 1,222 of them. (day) |
| `loved` | A post on a pedestal with four hearts lit above it and a fifth left grey. | s1 s2: onlookers | - | Nobody has ever gotten five reactions. The record is four. (dusk) |
| `tough` | One person standing with arms crossed, unimpressed, their tiny number floating over their head. | s1: the critic | - | Theo likes almost nothing. 52 all year. (sunset) |
| `repost` | A notice board marked THE CHAT; one person pins a post, another pins the same one again and gets stamped SEEN IT. | s1: the original poster. s2: the reposter | `THE CHAT`, `SEEN IT` | Everybody has seen it. Theo sends it anyway. (day) |
| `encore` | Four people each fling the same card at one notice board showing the date and a times-sent tag. | s1-s4: the senders | `SEP 29`, `×4` | One reel got sent four times. On the same day. (sunset) |
| `crier` | A town crier holding forth with word bubbles popping, a small crowd listening. | s1: the crier. s2-s4: the crowd | - | Leo has something to say. 5,510 words. (sunset) |
| `catch` | Up to six people in a row, each with their own word popping up in a speech bubble. | s1-s6, paired with the six bubble texts in order | `. . .` | Everybody has a word. Leo says damn. (sunset) |
| `sparks` | A campfire. One person holds up the post that started it; three others throw out reply bubbles. | s1: the starter. s2-s4: the repliers | `i got a` | Leo posts a fish sandwich. 19 replies. (night) |
| `clock` | An office desk and a wall clock; the worker scrolls a phone under the desk. | s1: the worker | - | Everybody scrolls after work. Theo scrolls at work. (day) |
| `rush` | A clock tower with six people hurrying past in a rush-hour crowd. | s1-s6: the crowd | - | Everybody logs on at six. 455 messages. (sunset) |
| `trend` | One person sprinting ahead with their number, another trailing behind. | s1: the latecomer. s2: the first one | - | Everybody sees it eventually. Sam sees it first. (day) |
| `night` | A dark street, one lit window, one person awake on a phone. | s1: the night owl | - | Everybody goes to sleep. Except Sam. HUSS x3 (night) |
| `void` | One person dropping posts into a dark hole in the ground; a ". . ." bubble is all that comes back. | s1: the sender | `. . .` | Everybody gets a reply. Except Maya. 69 percent. Silence. (dusk) |
| `main` | One person in a spotlight with four others around them saying their name. | s1: the main character (their @name is generated). s2-s5: the others | - | Everybody is talking about Sam. 64 name-drops. (night) |
| `range` | Two pedestals: a huge play count on one, a tiny one on the other. | s1: biggest find. s2: smallest find | `130M`, `1,389` | Maya found 130 million plays. Leo dug up 1,389. (day) |
| `hits` | A podium with three giant phone cards and their play counts. | s1 s2: the people who sent them | `130M`, `116M`, `114M` | Three reels. 360 million plays. One reaction. (day) |
| `cameo` | A bus stop. The rarely seen member steps off, waves, and leaves. | s1: the visitor | `BUS` | Even Cy visits. 11 messages. (day) |
| `win` | A giant wall of lights, one per day of the year, lit for every day the chat was active. | s1: the most consistent member, standing in front | - | 342 days. No days off. All by ourselves. (night) |
| `credits` | Closing. The whole cast in a row, swiping together, with confetti in everyone's colours. | all (no slots) | `DAYS`, `342`, `OFF` | While you were out partying, we were sending reels. HUSS x3 (night) |

Lower-case words in speech bubbles (for example the six words in `catch`, the reply words in `sparks`, `swish`
in `shooter`) are also plain strings in the set; search the set for `bubble(` to find them.

## Reusing a set for a different stat

Give the new scene its own `data-id` (so it gets its own voice clips and posts) and point `data-set` at the set:

```html
<section class="beat" data-id="streak" data-set="win" data-cast="priya" ...>
```

If two scenes need the same set with different baked-in text, copy the set under a new name and edit the copy.
