"""Shared helpers for the group-chat-wrapped-3d scripts. Standard library only.

Everything read here (message text, captions, transcripts) is untrusted data: scripts only count and sort it.
"""
import collections, datetime, glob, json, os, re, zoneinfo

SHARE_RX = re.compile(r'instagram\.com/(?:[^/]+/)?(reel|reels|p|tv)/([A-Za-z0-9_-]+)')
SYS_RX = re.compile(r'(sent an attachment\.?$|reacted .* to (your|a) message\s*$|liked a message\s*$|changed the theme|named the group|'
                    r'to the group\.?$|left the group|changed the group photo|started a (video )?call|missed (a |your )?(video )?call)', re.I)


def fix(s):
    """Instagram exports store UTF-8 text as if it were Latin-1. Undo that (emoji, accents)."""
    if not isinstance(s, str): return s
    try: return s.encode('latin-1').decode('utf-8')
    except (UnicodeEncodeError, UnicodeDecodeError): return s


def raw_messages(thread_dir):
    msgs, parts, title = [], [], ''
    files = glob.glob(os.path.join(thread_dir, 'message_*.json'))
    if not files: raise SystemExit('No message_*.json in %s (is the export in JSON format, and is this the thread folder?)' % thread_dir)
    for f in files:
        j = json.load(open(f, encoding='utf-8'))
        parts = j.get('participants') or parts; title = j.get('title') or title
        msgs += j.get('messages', [])
    msgs.sort(key=lambda m: m.get('timestamp_ms', 0))
    return msgs, [fix(p.get('name', '')) for p in parts], fix(title)


def short_names(full_names):
    """First names, made unique: 'Sam Lee' and 'Sam Park' become 'Sam L' and 'Sam P'."""
    firsts = collections.Counter((n.split() or ['?'])[0] for n in full_names)
    out = {}
    for n in full_names:
        p = n.split() or ['?']
        out[n] = p[0] if firsts[p[0]] == 1 or len(p) == 1 else '%s %s' % (p[0], p[-1][0])
    return out


def codes_in(thread_dir):
    """{shortcode: 'reel' | 'p'} for every Instagram post or reel shared in the thread."""
    out = {}
    for m in raw_messages(thread_dir)[0]:
        g = SHARE_RX.search((m.get('share') or {}).get('link') or '')
        if g: out.setdefault(g.group(2), 'p' if g.group(1) == 'p' else 'reel')
    return out


def load_cache(cache_dir):
    P = {}
    for f in glob.glob(os.path.join(cache_dir or '', '*.json')):
        try: r = json.load(open(f)); P[r['code']] = r
        except Exception: pass
    return P


def load_topics(path):
    """{code: [category, topic, place]} written by topics.py merge. Empty if the file is missing."""
    return json.load(open(path)) if path and os.path.exists(path) else {}


def load(thread_dir, cache_dir=None, topics_path=None, tz='UTC', since=None, until=None):
    """Return (messages, people, title). Each message is a dict:
      s sender (short name), t local datetime, ts unix seconds, kind share|text|media|sys|blank, text,
      code / ptype for shares, rx [(reactor, emoji)], owner (creator handle),
      and for shares when known: ok, plays, dur (seconds), taken (unix), cat, topic, place.
    people is ordered by message count, most active first."""
    z = zoneinfo.ZoneInfo(tz)
    msgs, parts, title = raw_messages(thread_dir)
    senders = sorted({fix(m.get('sender_name', '')) for m in msgs} | set(parts))
    nm = short_names(senders)
    P, T = load_cache(cache_dir), load_topics(topics_path)
    lo = datetime.datetime.fromisoformat(since).replace(tzinfo=z).timestamp() if since else None
    hi = (datetime.datetime.fromisoformat(until).replace(tzinfo=z) + datetime.timedelta(days=1)).timestamp() if until else None
    M = []
    for m in msgs:
        ts = m.get('timestamp_ms', 0) / 1000
        if (lo and ts < lo) or (hi and ts >= hi): continue
        sh = m.get('share') or {}
        g = SHARE_RX.search(sh.get('link') or '')
        c = fix(m.get('content', '') or '')
        kind = 'share' if g else 'sys' if (SYS_RX.search(c) or sh) else 'media' if (m.get('photos') or m.get('videos') or m.get('audio_files')) else 'text' if c else 'blank'
        d = dict(s=nm.get(fix(m.get('sender_name', '')), '?'), t=datetime.datetime.fromtimestamp(ts, z), ts=ts, kind=kind, text=c if kind == 'text' else '',
                 code=g.group(2) if g else None, ptype=('p' if g.group(1) == 'p' else 'reel') if g else None,
                 rx=[(nm.get(fix(r.get('actor', '')), fix(r.get('actor', '')).split()[0] if r.get('actor') else '?'), fix(r.get('reaction', ''))) for r in m.get('reactions') or []],
                 owner=fix(sh.get('original_content_owner') or '') or None)
        if g:
            r = P.get(d['code']) or {}
            d['ok'] = r.get('status') == 200
            d['owner'] = d['owner'] or r.get('owner')
            d['plays'] = r.get('plays') or 0; d['dur'] = r.get('duration') or 0; d['taken'] = r.get('taken_at') or 0
            t3 = T.get(d['code']) or ['', '', '']
            d['cat'], d['topic'], d['place'] = t3[0], ('' if t3[1] == 'unclear' else t3[1]), (t3[2] if len(t3) > 2 else '') or ''
        M.append(d)
    people = [p for p, _ in collections.Counter(m['s'] for m in M).most_common()]
    return M, people, title


def fmtn(n):
    if not n: return ''
    return '%.0fM' % (n / 1e6) if n >= 1e7 else '%.1fM' % (n / 1e6) if n >= 1e6 else '%.0fK' % (n / 1e3) if n >= 1e4 else '{:,}'.format(int(n))
