# How the page is put together

Everything is one file, `index.html`: styles, the scene markup, and one script. You edit three things: the cast
table, the scene sections, and the 3D sets. Leave the rest of the engine alone unless something is broken.

Contents: cast table · a scene · card parts · hook lines and narration · moods · writing a 3D set · helper list ·
camera · data markers · what not to touch

## 1. The cast table

Near the top of the script:

```js
var PEOPLE={
  maya:{name:'Maya',color:'#2f7df6',dark:'#1b3f8f',hat:'cap'},
  leo:{name:'Leo',color:'#e5432d',dark:'#7d2116',hat:'chef'}, ...};
```

- One entry per chat member, **most active first** (that order is used for the group line-ups).
- `key`: short lowercase id with no spaces. It is used in `data-p`, `data-cast` and `var(--key)`.
- `name`: as `stats.py` prints it (it appears on the name tag and the shirt).
- `color` / `dark`: shirt and trouser colours. Give each person a clearly different hue; `dark` is the same hue at
  about half the lightness. These also colour leaderboard bars and name tags.
- `hat`: `cap` (default), `chef`, `cone`, `headphones`, `brim`, `band`. `face`: `smile` (default) or `shades`.
  Spread them so silhouettes differ. To add a new accessory, extend `person()` next to the existing `c.hat===`
  lines.

Works from 2 people up to about 12; the group line-up shrinks to fit.

## 2. A scene

```html
<section class="beat" data-id="firehose" data-cast="maya" data-mood="day"
  data-cap="*Maya sends a reel. Then *1,101 more. *HUSS! *HUSS! *HUSS!"
  data-more="1,102 posts and reels. That is 37 percent of the whole feed. ... Leo is second with 998. Then Priya with 416.">
  <div class="hud"> ...the card... </div>
</section>
```

| Attribute | Meaning |
|---|---|
| `data-id` | Unique scene id. Names the voice clips (`vo/<id>.mp3`, `vo/<id>_b.mp3`), the phone posts and, by default, the 3D set. |
| `data-set` | Optional. Use another scene's 3D set (`data-set="shooter"`), so one set can serve several scenes. |
| `data-cast` | Comma-separated cast keys that fill the set's slots `s1, s2, ...` in order. `sets.md` says what each slot does. |
| `data-mood` | `night`, `dusk`, `sunset` or `day`. Vary them scene to scene. |
| `data-cap` | The hook line, shown one word at a time and spoken first. |
| `data-more` | The narration of the card, spoken second while the card is up. |

Scene order in the file is scroll order. To drop a scene, delete its section (its set can stay). The first scene
also holds the title block (`<div class="title">`): chat name, source and date range.

## 3. Card parts

The card (`.hud`) is hidden during the hook line and slides up when it ends. Use only what the scene needs:

```html
<p class="line">"Maya sends a reel. Then 1,101 more. Huss, huss, huss."</p>      the hook, as a quote
<div class="award"><span class="tag" style="--c:var(--maya)">Maya</span><h2>The Firehose</h2></div>
<p class="num"><b data-count="1102">1,102</b> huss: the most posts and reels sent</p>
<p class="why">That is 37% of the whole feed. All <b>17 reel dumps</b> ...</p>
<p class="board-title">Posts and reels sent</p>
<ol class="board" data-max="1102">
  <li data-p="maya" data-n="1102">Maya</li><li data-p="leo" data-n="998">Leo</li> ...
</ol>
```

- `.tag`: coloured name pill. For a whole-group scene use `<span class="tag" style="--c:var(--gold)">Everybody</span>`.
- `.num b[data-count]` counts up when the card appears. `data-suffix="%"` adds a unit. Without `data-count` the
  text is shown as written (use that for "130M", "1 in 14").
- `.board`: bars are `data-n / data-max`. `data-p` colours the bar; omit it for non-person rows (they turn gold).
  `data-show="7.3%"` overrides the printed value. The first row is highlighted as the winner. A wider label column:
  `style="--label:13em"`.
- `<div class="tiles"><div><b>16 h</b>of reels</div> ...</div>`: three or so big-number tiles.
- `<div class="pair"> <div>...award, num, why...</div> <div>...</div> </div>`: two awards side by side.
- `<ol class="posts"><li><a href="https://www.instagram.com/reel/CODE/">Hairstyle reel</a><small>Maya · May 17</small><b>130M</b></li></ol>`:
  a short list of linked posts. Link the post wherever a card mentions a specific one (`/reel/CODE/` or `/p/CODE/`).
- `<ul class="cast">`: the credits list, one `<li>` per person with their awards.

Keep cards short enough to leave the scene visible: `check.js` flags any card taller than the screen, and the
phone layout (400 px wide) is where it happens first.

## 4. Hook lines and narration

`data-cap`
- Words are separated by single spaces; each is shown alone, big, in the middle of the screen.
- Prefix a word with `*` to colour it gold: names, numbers, the punchline word.
- `*HUSS!` triggers the swipe, speed lines and camera shake. Exactly three in a row, or none.
- Keep it under about 14 words. Long words are shrunk to fit but read worse.

`data-more`
- Plain sentences the narrator can say: "37 percent", "April 29th", "nine reels in nine minutes", "at 6 p.m.".
- Words containing digits are highlighted automatically.
- Cover everything on the card: headline, side facts, top one to three of the leaderboard. No labels read aloud.
- No double spaces and no leading or trailing space: timing is one entry per space-separated word.

`voice.py` reads both attributes straight from the file, so there is nothing else to keep in sync. If you edit
either after recording, rerun `voice.py` (only the changed clip is recorded) and `build.py`.

Without voice files the page still works: captions run on a timer and the card appears after the hook line.

## 5. Moods

`night` (deep blue, stars, moon), `dusk` (purple), `sunset` (orange), `day` (blue sky). Lighting, sky and fog
blend between scenes. Match the mood to the stat (night owl at night, work hours by day) and avoid three of the
same in a row.

## 6. Writing a 3D set

Sets live in `var SETS={...}`. Each is a function that builds its props into group `g` (the scene's own patch of
street, origin at its centre, x to the right, y up, z towards the camera) and returns an update function called
every frame while the scene is on screen:

```js
shooter:function(g){
  plate(g,'#2b62b3');                                  // coloured ground plate, 22 x 12 by default
  var rim=hoop(g,8.6,0,1);floodlight(g,-10.3,-4.4);
  scoreboard(g,[PEOPLE.s1.name.toUpperCase(),'79'],['MISSES','21'],-1,10.4,-6.2);
  var l=person(g,'s1',-5,0,PI/2,1),bl=ball(g);         // slot s1 = first key in data-cast
  return function(t,p){                                // t = seconds, p = 0..1 progress through the hook line
    var u=t%2; ...move things...; l.body.position.y=S.huss;   // S.huss jumps to 1 on each HUSS! and decays
  }},
```

Format: write each set as `name:function(g){` on its own line inside `SETS`, like the existing ones.

Guidelines
- Stage within about x -10..10, z -7..4. Where things end up on screen: the camera finishes its arc about 25
  degrees round to the right of the scene, looking back at the centre, so props placed behind and beside a person
  appear shifted towards their neighbour; when a prop belongs to someone, put it under, on or directly in front of
  them. On desktop the card covers the lower left and the phone panel the right, so the clear area is the upper
  middle: keep the star near x 0 or raise them (a box to stand on works), and keep anything that must be read
  between y 3 and y 8. Above about y 9 is cropped at the top of a desktop screen. On phones the card covers the
  lower half and the scene is seen from further back.
- People are about 5.6 units tall at scale 1. `person(g,'s1',x,z,rotationY,scale,{noTag:true})` returns
  `{g, body, head, aL, aR, lL, lR}`; rotate `aL`/`aR` (arms) and `lL`/`lR` (legs) at the shoulder/hip, move
  `body.position.y` to bounce. Rotation 0 faces the camera; `PI/2` faces right.
- Refer to people as slots (`'s1'`, `PEOPLE.s2.color`), never by real key, so the set can be reused.
- Loop animations with `t`; use `p` for things that should build once (a counter climbing, a bar filling) and reset
  when `p` returns to 0 (Replay). `p` stays at 1 after the hook line ends. `reduce` is true when the viewer
  prefers reduced motion: jump straight to the end state.
- `cardNum(fallback)` returns the scene card's headline number (its first `data-count`), read while the set is
  being built. Use it instead of typing a figure into the set a second time; `firehose` and `shooter` do.
- A person can be lifted or moved as a whole with `c.g.position`; `bob()` and `wk()` only move the body within it
  (and `bob` already adds the HUSS jump).
- A HUSS means swiping a phone: `phoneOn(c)` once, then `swipePose(c,h)` each frame with `h` from `S.huss`, and
  `hussFx(g,[{key:'s1',x,z,s}])` returns a function to call with `S.huss` that flings a reel card and a "+1".
- Text in the world: `sign()` for boards, `label()` / `bubble()` for floating words, `scoreboard()` for two
  rows of name and number, `counter()` for a live "HUSS n" readout. Keep world text to a few words; the card
  carries the detail.
- Colours: saturated toy colours, `#10131c` for dark props, `#ffd23f` gold for highlights.
- Wrap nothing in try/catch: a set that throws is logged as `set <id>` and `check.js` reports it.

## 7. Helper list

| Helper | What it does |
|---|---|
| `B(parent,w,h,d,color,x,y,z,opts)` | A box (the basic building block). `opts` are material options, e.g. `{emissive:'#ff0',emissiveIntensity:2}` |
| `mesh(parent,geometry,material,x,y,z,noShadow)` | Any three.js geometry (`T` is `THREE`): `new T.ConeGeometry(...)`, `new T.TorusGeometry(...)` |
| `M(color,opts)` | Cached standard material |
| `grp(parent,x,y,z)` | An empty group to move several things together |
| `plate(g,color,w,d)` | Ground plate under the scene |
| `person(g,slot,x,z,ry,scale,opts)` | A blocky avatar with name tag (see above) |
| `wk(c,t,speed,amp)` / `bob(c,t,phase,height)` | Walk cycle / idle bounce for a person |
| `phoneOn(c)`, `swipePose(c,h)`, `hussFx(g,list)`, `pulse(t,i,period,len)` | The swipe: phone in hand, pose, flying reel, and a repeating 1-to-0 pulse for idle swipes |
| `counter(g,x,y,z,h)` | "HUSS n" readout; call `.set(n)` |
| `reel(g,color,scale)` | A reel card (phone-shaped card with a play triangle) |
| `label(g,text,h,x,y,z,{pill,bg,fg})` | Camera-facing text sprite; `bg:null` for bare text |
| `bubble(g,text,h,x,y,z)` | A speech-bubble label; animate with `pop()` |
| `sign(g,text,w,h,x,y,z,bg,fg,ry)` | A flat board with text (`\n` for two lines) on a post |
| `scoreboard(g,[name,n],[name,n],x,y,z)`, `hoop(g,x,z,dir)`, `floodlight(g,x,z)`, `ball(g)` | Basketball court props |
| `heart(g,color)` | A heart shape |
| `arc(obj,t,period,offset,dur,from,to,height)` | Throw an object along an arc on a loop; returns progress or -1 while hidden |
| `pop(obj,t,period,offset,dur,y0,rise,h)` | Make a label pop up, rise and vanish on a loop |
| `CT(w,h,draw)` | Canvas texture for anything custom |

Read two or three existing sets before writing one; they are short.

## 8. Camera

The camera flies to each scene and arcs in while the hook line plays. Two small tables after `SETS` adjust it per
set id. `WIDE={genres:1.32,...}` pulls the camera back on portrait screens for wide sets: 1 is the default, 1.15 to
1.35 suits most sets with people near the edges, and a full row of people can need 1.5 or more (the opening and
credits line-ups size themselves). `CX={hotdog:2.4}` moves the point the camera looks at along x, on every screen
size: a positive value moves the whole scene left on screen, a negative one moves it right (useful to bring a star
out from behind the desktop card). Judge both from the screenshots, desktop and phone.

## 9. Data markers

```js
var VO=/*VO-START*/{}/*VO-END*/;
var POSTS=/*POSTS-START*/{}/*POSTS-END*/;
```

`build.py` fills these from `vo/timing.json` and `posts.json`. Do not edit between the markers or remove them.

## 10. What not to touch

The autoplay timeline (`sched`, `tick`, `startScene`), the audio element handling, the phone panel and the resize
code are tuned and tested: captions follow the audio clock so the speed toggle stays in sync; audio starts only
after the first click because browsers require it; the phone hides below 1080 px wide and the 3D stage re-centres
beside it. If the user asks for a change there, make the smallest edit and rerun `check.js`.

Flags set by `build.py` for the hosted copy: `window.WRAPPED_EMBED` (real Instagram embeds in the phone; the
artifact version shows link cards instead because artifacts cannot load third-party frames) and
`window.WRAPPED_CLIPS` (see `clip-guide.md`).
