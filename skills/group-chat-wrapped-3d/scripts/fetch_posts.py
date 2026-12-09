"""Look up every post and reel shared in the chat with ScrapeCreators (creator, caption, plays, length, and for reels a speech transcript).

  python3 -I fetch_posts.py <thread_dir> <cache_dir> --estimate          # no API calls: how many lookups are left to do
  SC_KEY=... python3 -I fetch_posts.py <thread_dir> <cache_dir> [--workers 8] [--no-transcripts] [--limit N]

Resumable: one small JSON per post in cache_dir, so a rerun only fetches what is missing. The key is read from the
SC_KEY environment variable only; never write it into a file. Each post lookup and each transcript costs API credits.
"""
import collections, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import codes_in

args = sys.argv[1:]
def opt(name, default=None, flag=False):
    if name not in args: return default
    i = args.index(name)
    if flag: del args[i]; return True
    v = args[i + 1]; del args[i:i + 2]; return v
estimate = opt('--estimate', False, True); no_tr = opt('--no-transcripts', False, True)
workers = int(opt('--workers', 8)); limit = opt('--limit')
if len(args) < 2: raise SystemExit(__doc__)
thread_dir, cache = args[0], args[1]
os.makedirs(cache, exist_ok=True)
codes = codes_in(thread_dir)
if limit: codes = dict(list(codes.items())[:int(limit)])
FINAL = (400, 401, 402, 403, 404)

def load(code):
    p = os.path.join(cache, code + '.json')
    try: return json.load(open(p)) if os.path.exists(p) else None
    except Exception: return None
def save(rec):
    p = os.path.join(cache, rec['code'] + '.json'); tmp = p + '.tmp'
    json.dump(rec, open(tmp, 'w')); os.replace(tmp, p)

if estimate:
    need = sum(1 for c in codes if not (load(c) or {}).get('status'))
    tr = sum(1 for c in codes if (load(c) or {}).get('status') == 200 and (load(c) or {}).get('is_video') and not (load(c) or {}).get('t_tries'))
    print('unique posts and reels: %d   already looked up: %d   lookups still needed: %d   transcripts still possible: %d%s' % (
        len(codes), len(codes) - need, need, tr, ' (plus one per reel among the missing lookups)' if need else ''))
    sys.exit(0)

KEY = os.environ.get('SC_KEY') or sys.exit('Set SC_KEY in the environment (the ScrapeCreators API key).')

def call(path, u, extra='', tries=4, timeout=75):
    url = 'https://api.scrapecreators.com' + path + '?url=' + urllib.parse.quote(u, safe='') + extra
    last = (0, {})
    for attempt in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'x-api-key': KEY}), timeout=timeout)
            return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            body = e.read()
            try: j = json.loads(body)
            except Exception: j = {'message': body[:200].decode('utf-8', 'replace')}
            last = (e.code, j)
            if e.code in FINAL: return last
        except Exception as e:
            last = (0, {'message': repr(e)[:200]})
        time.sleep(1.5 * (attempt + 1))
    return last

def slim(j):
    m = j.get('xdt_shortcode_media') or (j.get('data') or {}).get('xdt_shortcode_media') or {}
    cap = (m.get('edge_media_to_caption') or {}).get('edges') or []
    o = m.get('owner') or {}
    return {'typename': m.get('__typename'), 'is_video': m.get('is_video'), 'duration': m.get('video_duration'),
            'plays': m.get('video_play_count'), 'likes': (m.get('edge_media_preview_like') or {}).get('count'),
            'comments': (m.get('edge_media_to_parent_comment') or {}).get('count'),
            'owner': o.get('username'), 'owner_name': o.get('full_name'), 'verified': o.get('is_verified'),
            'followers': (o.get('edge_followed_by') or {}).get('count'),
            'caption': (cap[0].get('node') or {}).get('text') if cap else None, 'taken_at': m.get('taken_at_timestamp'),
            'music': m.get('clips_music_attribution_info'), 'location': (m.get('location') or {}).get('name') if m.get('location') else None,
            'accessibility': m.get('accessibility_caption'), 'n_children': len((m.get('edge_sidecar_to_children') or {}).get('edges') or [])}

def info(code):
    rec = load(code)
    if rec and rec.get('status') in (200,) + FINAL: return 'cached'
    s, j = call('/v1/instagram/post', 'https://www.instagram.com/%s/%s/' % (codes[code], code), '&trim=true')
    rec = {'code': code, 'kind': codes[code], 'status': s}
    if s == 200: rec.update(slim(j))
    else: rec['error'] = str(j.get('message') or j.get('error') or '')[:200]
    if s in (200,) + FINAL: save(rec)
    return str(s)

def transcript(code):
    rec = load(code)
    if not rec or rec.get('status') != 200 or not rec.get('is_video'): return 'n/a'
    if rec.get('t_status') == 200 or rec.get('t_tries', 0) >= 2: return 'cached'
    s, t = call('/v2/instagram/media/transcript', 'https://www.instagram.com/%s/%s/' % (codes[code], code), tries=3, timeout=150)
    rec['t_status'] = s; rec['t_tries'] = rec.get('t_tries', 0) + 1
    if s == 200: rec['transcript'] = ' '.join((x.get('text') or '') for x in (t.get('transcripts') or []))
    else: rec['t_error'] = str(t.get('message') or '')[:120]
    save(rec)
    return str(s)

def run(name, fn):
    c = collections.Counter(); t0 = time.time(); n = 0
    with ThreadPoolExecutor(workers) as ex:
        for fut in as_completed([ex.submit(fn, c_) for c_ in codes]):
            c[fut.result()] += 1; n += 1
            if c.get('401', 0) + c.get('402', 0) >= 5 and n < 60:
                print('The API is refusing the key (401) or the account is out of credits (402). Stopping.', flush=True); os._exit(1)
            if n % 250 == 0: print(name, n, len(codes), dict(c), '%.0fs' % (time.time() - t0), flush=True)
    print(name, 'done', dict(c), '%.0fs' % (time.time() - t0), flush=True)

run('info', info); run('info-retry', info)
if not no_tr: run('transcript', transcript); run('transcript-retry', transcript)
