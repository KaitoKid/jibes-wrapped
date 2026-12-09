"""Crunch the chat into data.json: every number a Wrapped could be built on.

  python3 -I stats.py <thread_dir> <out data.json> [--cache DIR] [--topics topics/merged.json]
                      [--tz America/Los_Angeles] [--since 2026-01-01] [--until 2026-12-31] [--theme "hot dogs=hot ?dogs?|glizzy" ...]

Works with the export alone; the play-count, creator, length and topic sections fill in when --cache / --topics exist.
--theme counts a recurring subject (a regular expression over the topic tags), per person and per month;
repeat it for each running joke or obsession you spot in the topics list. Themes are remembered in data.json, so a
later run keeps the earlier ones. Read the matches (themes.<name>.examples) before trusting a count: a loose pattern
picks up unrelated posts.
Ask the user for the chat's time zone: hour-of-day stats are wrong without it.
"""
import collections, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import load, load_cache

args = sys.argv[1:]
def opt(name, default=None):
    if name not in args: return default
    i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
cache, topics, tz, since, until = opt('--cache'), opt('--topics'), opt('--tz', 'UTC'), opt('--since'), opt('--until')
themes = []
while '--theme' in args:  # --theme "hot dogs=hot ?dogs?|glizzy"  counts posts whose topic tag matches, per person and per month
    i = args.index('--theme'); themes.append(args[i + 1].split('=', 1)); del args[i:i + 2]
if len(args) < 2: raise SystemExit(__doc__)
if os.path.exists(args[1]):  # keep themes from earlier runs, so adding one does not drop the others
    try: themes = [[k, v] for k, v in json.load(open(args[1])).get('theme_patterns', {}).items() if k not in dict(themes)] + themes
    except Exception: pass
M, ppl, title = load(args[0], cache, topics, tz, since, until)
if not M: raise SystemExit('No messages in that date range.')
P = load_cache(cache); C = collections.Counter; DD = collections.defaultdict
shares = [m for m in M if m['kind'] == 'share']; texts = [m for m in M if m['kind'] == 'text']
tagged = [m for m in shares if m.get('cat')]
ok = [r for r in P.values() if r.get('status') == 200]
day = lambda m: m['t'].strftime('%b %-d'); clock = lambda m: m['t'].strftime('%-I:%M%p')
def card(m):
    return dict(by=m['s'], date=day(m), time=clock(m), owner=m.get('owner'), plays=m.get('plays') or None, code=m['code'], ptype=m['ptype'], topic=m.get('topic', ''), cat=m.get('cat', ''),
                caption=re.sub(r'\s+', ' ', (P.get(m['code'], {}).get('caption') or ''))[:160], rx=len(m['rx']), dur=m.get('dur') or None)
D = {'title': title, 'tz': tz, 'people': ppl, 'person': {}}
days = C(m['t'].date() for m in M)
gap = max(((b['ts'] - a['ts']) / 3600, a, b) for a, b in zip(M, M[1:])) if len(M) > 1 else (0, M[0], M[0])
D['totals'] = dict(messages=len(M), shares=len(shares), unique_posts=len({m['code'] for m in shares}), reels=len({m['code'] for m in shares if m['ptype'] == 'reel'}),
    creators=len({m['owner'] for m in shares if m['owner']}), texts=len(texts), words=sum(len(m['text'].split()) for m in texts), reactions=sum(len(m['rx']) for m in M),
    kinds=dict(C(m['kind'] for m in M)), active_days=len(days), span_days=(max(days) - min(days)).days + 1, first=str(min(days)), last=str(max(days)),
    avg_per_active_day=round(len(M) / len(days), 1), longest_silence_h=round(gap[0], 1), silence_from=day(gap[1]) + ' ' + clock(gap[1]), silence_to=day(gap[2]) + ' ' + clock(gap[2]),
    posts_looked_up=len(ok), transcripts=sum(1 for r in ok if r.get('transcript')), posts_tagged=len({m['code'] for m in tagged}))
# ---- time
D['months'] = dict(sorted(C(m['t'].strftime('%Y-%m') for m in M).items()))
D['months_shares'] = dict(sorted(C(m['t'].strftime('%Y-%m') for m in shares).items()))
D['hours'] = [sum(1 for m in M if m['t'].hour == h) for h in range(24)]
D['weekdays'] = [sum(1 for m in M if m['t'].weekday() == i) for i in range(7)]  # Monday first
bd = days.most_common(3); D['busiest_days'] = [(str(a), b) for a, b in bd]
D['busiest_day_text'] = [(m['s'], m['text'][:200]) for m in texts if m['t'].date() == bd[0][0]][:60]
D['busiest_day_topics'] = C(m['topic'] for m in tagged if m['t'].date() == bd[0][0] and m['topic']).most_common(6)
# ---- reactions
D['emoji'] = C(e for m in M for a, e in m['rx']).most_common(12)
D['superfans'] = [(a, b, n) for (a, b), n in C((a, m['s']) for m in M for a, e in m['rx'] if a != m['s']).most_common(15)]  # (who reacts, to whom, times)
D['emoji_by_person'] = {p: C(e for m in M for a, e in m['rx'] if a == p).most_common(6) for p in ppl}
D['emoji_owner'] = {e: C(a for m in M for a, x in m['rx'] if x == e).most_common(3) for e, _ in D['emoji'][:8]}
rxn = C(len(m['rx']) for m in shares); D['reactions_per_share'] = dict(sorted(rxn.items()))
D['most_reacted_shares'] = [card(m) | {'reactors': [a for a, _ in m['rx']]} for m in sorted(shares, key=lambda m: -len(m['rx']))[:12]]
D['most_reacted_texts'] = [(len(m['rx']), m['s'], m['text'][:300], day(m)) for m in sorted(texts, key=lambda m: -len(m['rx']))[:12]]
# ---- reposts: the same post sent again
seen = {}; reposts = []; sends = DD(list)
for m in shares:
    sends[m['code']].append(m)
    if m['code'] in seen: reposts.append(dict(by=m['s'], orig=seen[m['code']]['s'], days=round((m['ts'] - seen[m['code']]['ts']) / 86400, 1), code=m['code'], topic=m.get('topic', '')))
    else: seen[m['code']] = m
D['reposts'] = dict(n=len(reposts), by=C(r['by'] for r in reposts).most_common(), originals=C(r['orig'] for r in reposts).most_common(),
    pairs=[(a, b, n) for (a, b), n in C((r['by'], r['orig']) for r in reposts if r['by'] != r['orig']).most_common(8)],
    slowest=max(reposts, key=lambda r: r['days']) if reposts else None, fastest=min(reposts, key=lambda r: r['days']) if reposts else None,
    share_of_own={p: round(100 * sum(1 for r in reposts if r['by'] == p) / max(1, sum(1 for m in shares if m['s'] == p)), 1) for p in ppl})
D['sent_more_than_once'] = dict(n=sum(1 for v in sends.values() if len(v) > 1),
    top=[card(v[0]) | {'times': len(v), 'senders': [x['s'] for x in v], 'dates': sorted({day(x) for x in v}, key=lambda s: s)} for v in sorted(sends.values(), key=lambda v: -len(v))[:8] if len(v) > 1])
# ---- replies and ghosting
for i, m in enumerate(M):
    if m['kind'] != 'share': continue
    nxt = M[i + 1] if i + 1 < len(M) else None
    m['replied'] = bool(nxt and nxt['kind'] == 'text' and nxt['s'] != m['s'] and nxt['ts'] - m['ts'] < 6 * 3600)
    m['first_reply'] = nxt['s'] if m['replied'] else None
    if m.get('taken'): m['age'] = (m['ts'] - m['taken']) / 86400
D['first_replier'] = C(m['first_reply'] for m in shares if m['first_reply']).most_common()
tot_cat = C(m['cat'] for m in tagged); ncat = sum(tot_cat.values())
D['categories'] = tot_cat.most_common()
BORING = {'unclear', 'meme', 'relatable meme', 'meme clip', 'relatable', ''}
D['topics'] = [(t, n) for t, n in C(m['topic'] for m in tagged).most_common(120) if t not in BORING][:60]
D['places'] = C(m['place'] for m in tagged if m['place']).most_common(60)
tot_top = C(m['topic'] for m in tagged if m['topic'] not in BORING)
D['month_topics'] = {}
for mo in sorted({m['t'].strftime('%Y-%m') for m in tagged}):
    c = C(m['topic'] for m in tagged if m['t'].strftime('%Y-%m') == mo and m['topic'] not in BORING); k = sum(c.values()) or 1
    cc = C(m['cat'] for m in tagged if m['t'].strftime('%Y-%m') == mo)
    D['month_topics'][mo] = dict(top=c.most_common(5), distinctive=[(x, c[x]) for _, x in sorted(((c[x] / k) / (tot_top[x] / max(1, sum(tot_top.values()))), x) for x in c if c[x] >= 3)[-4:][::-1]],
                                 categories=cc.most_common(3), posts=sum(cc.values()))
D['themes'] = {}; D['theme_patterns'] = dict(themes)
for name, pat in themes:
    rx = re.compile(pat, re.I); hit = [m for m in shares if rx.search(m.get('topic') or '')]
    D['themes'][name] = dict(n=len(hit), unique=len({m['code'] for m in hit}), by=C(m['s'] for m in hit).most_common(), months=dict(sorted(C(m['t'].strftime('%Y-%m') for m in hit).items())),
                             share_of_posts='1 in %d' % round(len(shares) / len(hit)) if hit else None, examples=[card(m) for m in sorted(hit, key=lambda m: -len(m['rx']))[:4]])
# ---- per person
for p in ppl:
    mine = [m for m in M if m['s'] == p]; sh = [m for m in shares if m['s'] == p]; tx = [m for m in texts if m['s'] == p]
    cats = C(m['cat'] for m in sh if m.get('cat')); k = sum(cats.values()); ages = [m['age'] for m in sh if 'age' in m]
    pct = lambda a, b: round(100 * a / b, 1) if b else None
    D['person'][p] = dict(messages=len(mine), shares=len(sh), texts=len(tx), words=sum(len(m['text'].split()) for m in tx),
        reactions_given=sum(1 for m in M for a, e in m['rx'] if a == p), reactions_received=sum(len(m['rx']) for m in mine), reactions_on_shares=sum(len(m['rx']) for m in sh),
        hit_rate=pct(sum(1 for m in sh if m['rx']), len(sh)), ghosted=pct(sum(1 for m in sh if not m['rx'] and not m['replied']), len(sh)),
        ghosted_n=sum(1 for m in sh if not m['rx'] and not m['replied']), reacts_to_pct_of_others=pct(sum(1 for m in shares if m['s'] != p and any(a == p for a, _ in m['rx'])), sum(1 for m in shares if m['s'] != p)),
        late_night_pct=pct(sum(1 for m in mine if m['t'].hour < 5), len(mine)), late_night_n=sum(1 for m in mine if m['t'].hour < 5),
        work_hours_pct=pct(sum(1 for m in sh if m['t'].weekday() < 5 and 9 <= m['t'].hour < 17), len(sh)),
        peak_hour=C(m['t'].hour for m in mine).most_common(1)[0][0], hours=[sum(1 for m in mine if m['t'].hour == h) for h in range(24)],
        categories=cats.most_common(5), signature=[(x, v, round(l, 1)) for l, x, v in sorted(((cats[x] / k) / (tot_cat[x] / ncat), x, cats[x]) for x in cats if cats[x] >= 5 and x != 'other')[-4:][::-1]] if k >= 20 else [],
        topics=C(m['topic'] for m in sh if m.get('topic') and m['topic'] not in BORING).most_common(8),
        same_day_pct=pct(sum(a < 1 for a in ages), len(ages)) if len(ages) > 5 else None, median_post_age_days=round(statistics.median(ages), 1) if len(ages) > 5 else None,
        hours_of_reels_sent=round(sum(m.get('dur', 0) for m in sh) / 3600, 1), reposts=sum(1 for r in reposts if r['by'] == p),
        first=day(mine[0]), last=day(mine[-1]), active_days=len({m['t'].date() for m in mine}),
        avg_words=round(statistics.mean(len(m['text'].split()) for m in tx), 1) if tx else None, top_creators=C(m['owner'] for m in sh if m['owner']).most_common(3),
        first_replies=sum(1 for m in shares if m.get('first_reply') == p), caps=sum(1 for m in tx if len(m['text']) > 7 and m['text'].isupper()), questions=sum(1 for m in tx if '?' in m['text']))
# ---- bursts: one person firing off posts within three minutes of each other
best = []; run = []
for m in shares + [None]:
    if m and run and m['s'] == run[-1]['s'] and m['ts'] - run[-1]['ts'] < 180: run.append(m)
    else:
        if len(run) > 3: best.append((len(run), run[0]['s'], day(run[0]) + ' ' + clock(run[0]), round((run[-1]['ts'] - run[0]['ts']) / 60), [x.get('topic', '') for x in run]))
        run = [m] if m else []
D['bursts'] = sorted(best, reverse=True)[:6]; D['bursts_by'] = C(b[1] for b in best).most_common()
# ---- the posts themselves (needs --cache)
uniq = {}
for m in shares:
    if m['code'] not in uniq and m.get('plays'): uniq[m['code']] = m
pl = sorted(uniq.values(), key=lambda m: m['plays'])
if pl:
    D['most_played'] = [card(m) for m in pl[-6:][::-1]]; D['least_played'] = [card(m) for m in pl[:6]]
    D['total_plays'] = sum(m['plays'] for m in pl); D['median_plays'] = statistics.median(m['plays'] for m in pl)
durs = sorted((m for m in shares if m.get('dur')), key=lambda m: m['dur'])
if durs:
    D['hours_of_reels'] = round(sum(r.get('duration') or 0 for r in ok) / 3600, 1); D['hours_of_reels_counting_repeats'] = round(sum(m['dur'] for m in durs) / 3600, 1)
    D['longest_reel'] = card(durs[-1]); D['median_reel_seconds'] = statistics.median(m['dur'] for m in durs)
cr = C(m['owner'] for m in shares if m['owner'])
D['creators'] = [dict(owner=o, n=n, by=C(m['s'] for m in shares if m['owner'] == o).most_common(3), cat=(C(m['cat'] for m in shares if m['owner'] == o and m.get('cat')).most_common(1) or [('', 0)])[0][0]) for o, n in cr.most_common(12)]
D['creators_seen_once'] = sum(1 for n in cr.values() if n == 1)
aged = [m for m in shares if 'age' in m]
if aged: D['freshness'] = dict(within_the_hour=sum(1 for m in aged if m['age'] < 1 / 24), n=len(aged), oldest=card(max(aged, key=lambda m: m['age'])) | {'age_years': round(max(m['age'] for m in aged) / 365, 1)})
D['music'] = C((r['music'].get('artist_name'), r['music'].get('song_name')) for r in ok if r.get('music') and r['music'].get('song_name') and not r['music'].get('uses_original_audio')).most_common(6)
# ---- conversation starters: text replies that follow a post before the next post, with gaps under 20 minutes
spark = []
for i, m in enumerate(M):
    if m['kind'] != 'share': continue
    n = 0; who = set(); j = i + 1; conv = []
    while j < len(M) and M[j]['kind'] != 'share' and M[j]['ts'] - M[j - 1]['ts'] < 1200:
        if M[j]['text']: n += 1; who.add(M[j]['s']); conv.append((M[j]['s'], M[j]['text'][:160]))
        j += 1
    spark.append((n, len(who), card(m), conv[:20]))
D['conversation_starters'] = sorted(spark, key=lambda x: -x[0])[:6]
D['late_night_shares'] = [card(m) for m in shares if 2 <= m['t'].hour < 5][:15]
# ---- words
pats = dict(lol=r'\blo+l\b', lmao=r'\blma+o+\b', haha=r'\b(ha){2,}h?\b', wtf=r'\bwtf\b', omg=r'\bomg\b', bruh=r'\bbruh', holy=r'\bholy\b', lesgo=r'\bles+go+\b|\blets go+\b', damn=r'\bdamn+\b',
            wait=r'^wait\b', fr=r'\bfr\b', ngl=r'\bngl\b', smh=r'\bsmh+\b', wow=r'\bwow+\b', need=r'\bneed\b', crazy=r'\bcrazy\b', fire=r'\bfire\b|🔥', nah=r'\bnah+\b', bro=r'\bbro\b',
            lowkey=r'\blowkey\b', peak=r'\bpeak\b', cooked=r'\bcooked\b', real=r'^real\b', same=r'^same\b', dead=r'\bdead\b|💀', slay=r'\bslay')
lex = DD(C)
for m in texts:
    t = m['text'].lower()
    for k, pat in pats.items():
        if re.search(pat, t): lex[m['s']][k] += 1
D['slang_by_person'] = {p: dict(c.most_common()) for p, c in lex.items()}
STOP = set("the and you that this for are was with have not but its it's just like they what when all get one out got can how from there too your about has been would them him her she his our who why did don't dont i'm im that's thats so is it to of in a i on be we he at me my do no or if up as an u ur".split())
df = C(); per = DD(C); bg = DD(C); dfb = C()
for m in texts:
    ws = re.findall(r"[a-z']{2,}", m['text'].lower())
    for w in set(ws): per[m['s']][w] += 1; df[w] += 1
    for b in set(zip(ws, ws[1:])): bg[m['s']][' '.join(b)] += 1; dfb[' '.join(b)] += 1
D['catchphrases'] = {}
for p in ppl:
    n = sum(1 for m in texts if m['s'] == p)
    if n < 30: continue
    sc = sorted(((c / n) / ((df[w] - c + 1) / (len(texts) - n + 1)), w, c) for w, c in per[p].items() if c >= 5 and w not in STOP)[-14:][::-1]
    sb = sorted(((c / n) / ((dfb[w] - c + 1) / (len(texts) - n + 1)), w, c) for w, c in bg[p].items() if c >= 4)[-10:][::-1]
    D['catchphrases'][p] = dict(words=[(w, c) for _, w, c in sc], phrases=[(w, c) for _, w, c in sb], whole_messages=C(m['text'].lower().strip() for m in texts if m['s'] == p).most_common(8))
D['top_words'] = [(w, c) for w, c in df.most_common(250) if w not in STOP and len(w) > 2][:50]
D['repeated_messages'] = [(t, n) for t, n in C(m['text'].lower().strip() for m in texts if len(m['text']) > 3).most_common(25) if n > 2]
first_names = [re.escape(p.split()[0].lower()) for p in ppl if p and p != '?']
if first_names: D['name_mentions'] = C(w for m in texts for w in re.findall(r'\b(%s)\b' % '|'.join(first_names), m['text'].lower())).most_common()
D['longest_message'] = max(((len(m['text'].split()), m['s'], m['text'][:600], day(m)) for m in texts), default=None)
os.makedirs(os.path.dirname(os.path.abspath(args[1])), exist_ok=True)
json.dump(D, open(args[1], 'w'), ensure_ascii=False, default=str, indent=1)
t = D['totals']
print('%s: %d messages, %d shares (%d unique), %d people, %s to %s' % (title, t['messages'], t['shares'], t['unique_posts'], len(ppl), t['first'], t['last']))
print('people:', ', '.join('%s %d' % (p, D['person'][p]['messages']) for p in ppl))
print('wrote %s (%d KB). Sections: %s' % (args[1], os.path.getsize(args[1]) // 1024, ', '.join(D)))
