"""Prepare posts for topic tagging by subagents, then merge what they wrote.

  python3 -I topics.py prep  <thread_dir> <cache_dir> <topics_dir> [--batch 350]   # writes in_0.txt, in_1.txt, ...
  python3 -I topics.py merge <topics_dir>                                          # reads out_*.txt, writes merged.json

Each in_N.txt line:  CODE | @creator | video-or-image | CAPTION: ... | SAID: ... | LOC: ...
Each out_N.txt line: CODE|CATEGORY|TOPIC|PLACE      (see references/topic-tagging.md for the brief to give each subagent)
"""
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import codes_in, load_cache

args = sys.argv[1:]
if len(args) < 2: raise SystemExit(__doc__)
clean = lambda s, n: re.sub(r'[\s|]+', ' ', s or '').strip()[:n]

if args[0] == 'prep':
    batch = 350
    if '--batch' in args: i = args.index('--batch'); batch = int(args[i + 1]); del args[i:i + 2]
    thread_dir, cache, out = args[1], args[2], args[3]
    os.makedirs(out, exist_ok=True)
    P = load_cache(cache); done = {}
    if os.path.exists(os.path.join(out, 'merged.json')): done = json.load(open(os.path.join(out, 'merged.json')))
    lines = []
    for code in codes_in(thread_dir):
        r = P.get(code)
        if not r or r.get('status') != 200 or code in done: continue
        lines.append('%s | @%s | %s | CAPTION: %s | SAID: %s | LOC: %s' % (code, r.get('owner') or '', 'video' if r.get('is_video') else 'image',
                     clean(r.get('caption'), 320), clean(r.get('transcript'), 320), clean(r.get('location'), 60)))
    for f in glob.glob(os.path.join(out, 'in_*.txt')): os.remove(f)
    n = 0
    for i in range(0, len(lines), batch):
        open(os.path.join(out, 'in_%d.txt' % n), 'w', encoding='utf-8').write('\n'.join(lines[i:i + batch]) + '\n'); n += 1
    print('%d posts to tag in %d batch file(s) of up to %d (already tagged: %d)' % (len(lines), n, batch, len(done)))
elif args[0] == 'merge':
    out = args[1]
    T = json.load(open(os.path.join(out, 'merged.json'))) if os.path.exists(os.path.join(out, 'merged.json')) else {}
    want = set(); bad = 0
    for f in glob.glob(os.path.join(out, 'in_*.txt')):
        want |= {l.split('|')[0].strip() for l in open(f, encoding='utf-8') if l.strip()}
    for f in sorted(glob.glob(os.path.join(out, 'out_*.txt'))):
        for line in open(f, encoding='utf-8'):
            p = [x.strip() for x in line.rstrip('\n').split('|')]
            if len(p) < 3 or not re.fullmatch(r'[A-Za-z0-9_-]+', p[0]): bad += bool(line.strip()); continue
            T[p[0]] = [p[1].lower(), p[2].lower(), p[3] if len(p) > 3 else '']
    json.dump(T, open(os.path.join(out, 'merged.json'), 'w'), ensure_ascii=False)
    missing = sorted(want - set(T))
    print('tagged %d   unreadable lines %d   still missing %d' % (len(T), bad, len(missing)))
    print('categories', collections.Counter(v[0] for v in T.values()).most_common())
    if missing: print('missing codes (rerun prep to batch just these):', ' '.join(missing[:30]), '...' if len(missing) > 30 else '')
else:
    raise SystemExit(__doc__)
