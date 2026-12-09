"""Choose the real posts the phone shows beside each scene.

  python3 -I posts.py <thread_dir> <spec.json> <out posts.json> --cache DIR [--topics topics/merged.json] [--tz ...] [--since ...] [--until ...]

spec.json maps a scene id to one selector or a list of selectors; their picks are joined in order (duplicates dropped, at most 7 per scene):
  {"firehose": {"by": "Maya", "date": "04-29", "n": 6, "sort": "time"},
   "topics":   [{"topic": "hot ?dog", "n": 3}, {"topic": "chiikawa", "n": 2}],
   "hype":     {"by": "Leo", "reacted_by": "Nora"}}

Filters (all optional, all must match):
  by            sender's name                      kind         "reel" or "p"
  topic, cat, place, creator   regular expression on the AI topic / category / place / creator handle
  date "MM-DD", month 1-12, hour [from, to)        weekday true (Mon-Fri) / false
  reacted_by    name            emoji             an emoji someone (or reacted_by) reacted with
  min_rx        at least this many reactions       no_response  true = no reaction and no reply
  replied_by    name of someone who replied within 3 hours       said   regular expression on those replies
  first_reply_by  name of whoever replied first
  fresh         true = sent within a day of being posted         repeat  true = this post had already been sent before
  times         at least this many sends of the same post
Order:  sort = rx (default) | plays | -plays | dur | replies | time | -time | times        n = how many (default 5)
Only posts that still exist (looked up successfully) are used, so embeds do not show "post unavailable".
"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import load, fmtn

args = sys.argv[1:]
def opt(name, default=None):
    if name not in args: return default
    i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
cache, topics, tz, since, until = opt('--cache'), opt('--topics'), opt('--tz', 'UTC'), opt('--since'), opt('--until')
if len(args) < 3: raise SystemExit(__doc__)
M, ppl, _ = load(args[0], cache, topics, tz, since, until)
spec = json.load(open(args[1]))
shares = []; cur = None; seen = collections.Counter(); total = collections.Counter(m['code'] for m in M if m['kind'] == 'share')
for m in M:
    if m['kind'] == 'share':
        m['rep'] = []; m['nth'] = seen[m['code']]; seen[m['code']] += 1; m['times'] = total[m['code']]; cur = m; shares.append(m)
    elif m['kind'] == 'text' and cur is not None and m['ts'] - cur['ts'] < 3 * 3600 and m['s'] != cur['s']:
        cur['rep'].append((m['s'], m['text'].lower()))
ok = [s for s in shares if s.get('ok')]
if not ok: raise SystemExit('No looked-up posts: run fetch_posts.py first and pass --cache.')
rxs = lambda p: re.compile(p, re.I)
def match(s, f):
    if 'by' in f and s['s'] != f['by']: return False
    if 'kind' in f and s['ptype'] != f['kind']: return False
    for k, field in (('topic', 'topic'), ('cat', 'cat'), ('place', 'place'), ('creator', 'owner')):
        if k in f and not rxs(f[k]).search(s.get(field) or ''): return False
    if 'date' in f and s['t'].strftime('%m-%d') != f['date']: return False
    if 'month' in f and s['t'].month != f['month']: return False
    if 'hour' in f and not (f['hour'][0] <= s['t'].hour < f['hour'][1]): return False
    if 'weekday' in f and (s['t'].weekday() < 5) != bool(f['weekday']): return False
    if 'reacted_by' in f or 'emoji' in f:
        if not any((('reacted_by' not in f) or a == f['reacted_by']) and (('emoji' not in f) or f['emoji'] in e) for a, e in s['rx']): return False
    if 'min_rx' in f and len(s['rx']) < f['min_rx']: return False
    if f.get('no_response') and (s['rx'] or s['rep']): return False
    if 'replied_by' in f or 'said' in f:
        if not any((('replied_by' not in f) or a == f['replied_by']) and (('said' not in f) or rxs(f['said']).search(t)) for a, t in s['rep']): return False
    if 'first_reply_by' in f and not (s['rep'] and s['rep'][0][0] == f['first_reply_by']): return False
    if f.get('fresh') and not (s.get('taken') and 0 <= s['ts'] - s['taken'] < 86400): return False
    if f.get('repeat') and not s['nth']: return False
    if 'times' in f and s['times'] < f['times']: return False
    return True
KEYS = {'rx': lambda s: (-len(s['rx']), -s['plays']), 'plays': lambda s: -s['plays'], '-plays': lambda s: s['plays'] or 1e18, 'dur': lambda s: -s['dur'],
        'replies': lambda s: (-len(s['rep']), -len(s['rx'])), 'time': lambda s: s['ts'], '-time': lambda s: -s['ts'], 'times': lambda s: (-s['times'], s['ts'])}
KNOWN = {'by', 'kind', 'topic', 'cat', 'place', 'creator', 'date', 'month', 'hour', 'weekday', 'reacted_by', 'emoji', 'min_rx', 'no_response', 'replied_by', 'said', 'first_reply_by', 'fresh', 'repeat', 'times', 'sort', 'n'}
out = {}
for scene, sels in spec.items():
    picks = []; used = set()
    for f in (sels if isinstance(sels, list) else [sels]):
        bad = set(f) - KNOWN
        if bad: raise SystemExit('%s: unknown selector key(s) %s' % (scene, ', '.join(sorted(bad))))
        if 'by' in f and f['by'] not in ppl: raise SystemExit('%s: nobody called %r; people are %s' % (scene, f['by'], ', '.join(ppl)))
        got = 0
        for s in sorted((s for s in ok if match(s, f)), key=KEYS[f.get('sort', 'rx')]):
            if s['code'] in used: continue
            used.add(s['code']); picks.append(s); got += 1
            if got >= f.get('n', 5): break
    out[scene] = [dict(c=s['code'], k=s['ptype'], by=s['s'], d=s['t'].strftime('%b %-d'), o=s.get('owner') or '', t=(s.get('topic') or '')[:48], n=fmtn(s['plays'])) for s in picks[:7]]
    print('%-10s %d  %s' % (scene, len(out[scene]), '; '.join('%s: %s' % (p['by'], p['t'] or '@' + p['o']) for p in out[scene])[:140]))
    if not out[scene]: print('   ^ nothing matched; loosen the selector (the phone keeps showing the previous scene\'s posts)')
json.dump(out, open(args[2], 'w'), ensure_ascii=False, separators=(',', ':'))
print('wrote', args[2], os.path.getsize(args[2]), 'bytes')
