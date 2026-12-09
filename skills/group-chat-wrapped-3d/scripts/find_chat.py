"""Find the group chat inside an Instagram data export.

  python3 -I find_chat.py <export.zip | export-folder> [name words...] [--extract DIR]

With a .zip, pass --extract DIR: only the message JSON is unpacked (no photos or videos), which keeps it small and fast.
Prints the biggest threads, and if name words are given, the folder of the best match on the last line as  THREAD <path>.
"""
import collections, datetime, glob, json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import fix, SHARE_RX

args = sys.argv[1:]
extract = None
if '--extract' in args:
    i = args.index('--extract'); extract = args[i + 1]; del args[i:i + 2]
if not args: raise SystemExit(__doc__)
root, query = args[0], ' '.join(args[1:]).lower()

if root.lower().endswith('.zip'):
    if not extract: raise SystemExit('Pass --extract DIR to unpack the message files from the zip.')
    n = html = 0
    with zipfile.ZipFile(root) as z:
        for name in z.namelist():
            if re.search(r'messages/inbox/[^/]+/message_\d+\.html$', name): html += 1
            if not re.search(r'messages/inbox/[^/]+/message_\d+\.json$', name): continue
            dest = os.path.realpath(os.path.join(extract, name))
            if not dest.startswith(os.path.realpath(extract) + os.sep): continue  # never write outside the target folder
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with z.open(name) as src, open(dest, 'wb') as out: out.write(src.read())
            n += 1
    print('extracted %d message files to %s' % (n, extract))
    if not n and html: raise SystemExit('This export is in HTML format. Ask the user to request it again from Instagram with Format: JSON.')
    root = extract

inboxes = [d for d in glob.glob(os.path.join(root, '**', 'messages', 'inbox'), recursive=True) if os.path.isdir(d)]
if os.path.basename(os.path.normpath(root)) == 'inbox': inboxes.append(root)
if not inboxes:
    if glob.glob(os.path.join(root, '**', 'message_*.html'), recursive=True):
        raise SystemExit('This export is in HTML format. Ask the user to request it again from Instagram with Format: JSON.')
    raise SystemExit('No messages/inbox folder under %s. The export needs to include Messages.' % root)

rows = []
for inbox in inboxes:
    for d in sorted(glob.glob(os.path.join(inbox, '*'))):
        msgs, parts, title = [], [], ''
        for f in glob.glob(os.path.join(d, 'message_*.json')):
            try: j = json.load(open(f, encoding='utf-8'))
            except Exception: continue
            parts = j.get('participants') or parts; title = fix(j.get('title') or title); msgs += j.get('messages', [])
        if not msgs: continue
        ts = [m.get('timestamp_ms', 0) for m in msgs]
        day = lambda t: datetime.datetime.fromtimestamp(t / 1000, datetime.timezone.utc).strftime('%Y-%m-%d')
        shares = sum(1 for m in msgs if SHARE_RX.search((m.get('share') or {}).get('link') or ''))
        rows.append(dict(n=len(msgs), people=len(parts), shares=shares, first=day(min(ts)), last=day(max(ts)), title=title, dir=d,
                         names=', '.join(sorted(fix(p.get('name', '')).split()[0] for p in parts if p.get('name')))[:70]))
rows.sort(key=lambda r: -r['n'])
print('%7s %6s %7s  %-10s %-10s  %s' % ('msgs', 'people', 'shares', 'first', 'last', 'title  [folder]  (members)'))
for r in rows[:25]:
    print('%7d %6d %7d  %-10s %-10s  %s  [%s]  (%s)' % (r['n'], r['people'], r['shares'], r['first'], r['last'], r['title'], os.path.basename(r['dir']), r['names']))
print('%d threads, %d with 3+ people' % (len(rows), sum(1 for r in rows if r['people'] > 2)))
if query:
    words = query.split()
    hit = [r for r in rows if all(w in (r['title'] + ' ' + os.path.basename(r['dir'])).lower() for w in words)]
    if len(hit) > 1: print('Several threads match %r; the biggest is used. Confirm with the user if that is not obviously right.' % query)
    if not hit: raise SystemExit('No thread title matches %r. Pick one from the list above and confirm it with the user.' % query)
    print('THREAD', hit[0]['dir'])
