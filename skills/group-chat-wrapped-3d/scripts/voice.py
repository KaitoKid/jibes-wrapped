"""Record the narrator with ElevenLabs: two clips per scene (the hook line, then the whole card), with per-word timings.

  python3 -I voice.py <work_dir> --dry-run                      # what would be recorded, how many characters, quota left
  EL_KEY=... python3 -I voice.py <work_dir> [--voice ID] [--pitch 1.35] [--only id,id] [--say Siobhan=Shiv-awn ...]

Reads the lines straight from <work_dir>/index.html (data-cap and data-more of each scene), so audio and captions can
never drift apart. Writes vo_natural/<clip>.mp3 (as recorded), vo/<clip>.mp3 (pitched up, same length) and vo/timing.json.
Only lines whose text changed since the last run are recorded again, so fixing one card costs one clip.
--say swaps the spelling sent to the voice for one word (captions keep the real spelling); the replacement must be one word.
The key is read from the EL_KEY environment variable only. Needs ffmpeg for the pitch step.
"""
import base64, concurrent.futures as cf, hashlib, html, json, os, re, shutil, subprocess, sys, urllib.error, urllib.request

args = sys.argv[1:]
def opt(name, default=None, flag=False, multi=False):
    vals = []
    while name in args:
        i = args.index(name)
        if flag: del args[i]; return True
        vals.append(args[i + 1]); del args[i:i + 2]
    return vals if multi else (vals[-1] if vals else default)
dry = opt('--dry-run', False, True)
voice = opt('--voice', 'pNInz6obpgDQGcFmaJgB')  # "Adam", the deep narrator voice from the meme
pitch = float(opt('--pitch', 1.35)); only = opt('--only'); say = dict(x.split('=', 1) for x in opt('--say', multi=True))
if not args: raise SystemExit(__doc__)
W = args[0]
for k, v in say.items():
    if ' ' in v: raise SystemExit('--say %s=%s: the replacement must be a single word (use hyphens), or the captions fall out of step.' % (k, v))
page = open(os.path.join(W, 'index.html'), encoding='utf-8').read()
clips = {}  # clip name -> text sent to the voice
for tag in re.findall(r'<section class="beat"[^>]*>', page):
    at = {k: html.unescape(v) for k, v in re.findall(r'data-([\w-]+)="([^"]*)"', tag)}
    sid = at.get('id')
    for name, text in ((sid, at.get('cap', '')), (sid + '_b', at.get('more', ''))):
        if not text: continue
        if '  ' in text or text != text.strip(): raise SystemExit('%s: double or stray spaces in the text; captions are timed one word per space.' % name)
        words = []
        for w in text.split(' '):
            w = w.lstrip('*')
            if w == 'HUSS!': w = 'Huss!'
            core = re.sub(r"^\W+|\W+$", '', w)
            if core in say: w = w.replace(core, say[core])
            words.append(w)
        clips[name] = ' '.join(words)
if not dry: os.makedirs(os.path.join(W, 'vo'), exist_ok=True); os.makedirs(os.path.join(W, 'vo_natural'), exist_ok=True)
mpath = os.path.join(W, 'vo', 'manifest.json')
man = json.load(open(mpath)) if os.path.exists(mpath) else {}
sig = lambda text: hashlib.sha1(('%s|%s|%s' % (voice, pitch, text)).encode()).hexdigest()[:16]
todo = [(n, t) for n, t in clips.items() if not (man.get(n, {}).get('sig') == sig(t) and os.path.exists(os.path.join(W, 'vo', n + '.mp3')))]
if only: keep = set(only.split(',')); todo = [(n, t) for n, t in todo if n in keep or n[:-2] in keep]
chars = sum(len(t) for _, t in todo)
print('%d clips in the page, %d to record, %d characters' % (len(clips), len(todo), chars))
KEY = os.environ.get('EL_KEY')
if KEY:
    try:
        sub = json.load(urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/user/subscription', headers={'xi-api-key': KEY}), timeout=30))
        left = sub.get('character_limit', 0) - sub.get('character_count', 0)
        print('ElevenLabs plan: %s, %d characters left this period%s' % (sub.get('tier'), left, '' if left >= chars else '  <-- NOT ENOUGH for this run'))
    except Exception as e: print('could not read the ElevenLabs quota:', repr(e)[:120])
if dry:
    if not KEY: print('(set EL_KEY to also see how many characters the account has left)')
    for n, t in todo: print('  %-12s %4d  %s' % (n, len(t), t[:90]))
    sys.exit(0)
if not KEY: sys.exit('Set EL_KEY in the environment (the ElevenLabs API key).')
if todo and pitch != 1 and not shutil.which('ffmpeg'): sys.exit('ffmpeg is needed for the pitch step (or pass --pitch 1).')

def one(item):
    name, text = item
    body = json.dumps({'text': text, 'model_id': 'eleven_multilingual_v2', 'voice_settings': {'stability': 0.45, 'similarity_boost': 0.8, 'style': 0.0, 'use_speaker_boost': True}}).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps?output_format=mp3_44100_64' % voice, data=body, headers={'xi-api-key': KEY, 'Content-Type': 'application/json'})
    r = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as f: r = json.load(f)
            break
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode('utf8', 'replace')
            if e.code in (401, 402, 403) or attempt == 3: return name, 'HTTP %s %s' % (e.code, msg)
        except Exception as e:
            if attempt == 3: return name, repr(e)[:200]
    nat = os.path.join(W, 'vo_natural', name + '.mp3'); out = os.path.join(W, 'vo', name + '.mp3')
    open(nat, 'wb').write(base64.b64decode(r['audio_base64']))
    al = r['alignment']; ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    starts = [round(st[i], 3) for i in range(len(ch)) if ch[i] != ' ' and (i == 0 or ch[i - 1] == ' ')]
    if len(starts) != len(text.split(' ')): return name, 'timing mismatch: %d word starts for %d words' % (len(starts), len(text.split(' ')))
    if pitch == 1: shutil.copyfile(nat, out)
    else:  # raise the pitch, then stretch back to the original length so the word timings still hold
        p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', nat, '-af', 'asetrate=44100*%s,aresample=44100,atempo=1/%s' % (pitch, pitch), '-ac', '1', '-b:a', '64k', out], capture_output=True, text=True)
        if p.returncode: return name, 'ffmpeg: ' + p.stderr[:200]
    return name, {'sig': sig(text), 't': starts, 'd': round(en[-1], 3)}

failed = []
with cf.ThreadPoolExecutor(2) as ex:  # the free plan allows two requests at a time
    for name, res in ex.map(one, todo):
        if isinstance(res, str): failed.append(name); print('FAILED', name, res)
        else: man[name] = res; print('ok', name, len(res['t']), 'words', res['d'], 's')
        json.dump(man, open(mpath, 'w'))
timing = {}
for name in clips:
    m = man.get(name)
    if not m or m.get('sig') != sig(clips[name]) or name.endswith('_b'): continue
    timing[name] = {'t': m['t'], 'd': m['d']}
    b = man.get(name + '_b')
    if b and name + '_b' in clips and b.get('sig') == sig(clips[name + '_b']): timing[name]['b'] = {'t': b['t'], 'd': b['d']}
json.dump(timing, open(os.path.join(W, 'vo', 'timing.json'), 'w'), separators=(',', ':'))
stale = [f for f in os.listdir(os.path.join(W, 'vo')) if f.endswith('.mp3') and f[:-4] not in clips]
for f in stale: os.remove(os.path.join(W, 'vo', f))
print('timing.json covers %d of %d scenes%s%s' % (len(timing), sum(1 for n in clips if not n.endswith('_b')), '; removed %d stale clip(s)' % len(stale) if stale else '', '; FAILED: ' + ', '.join(failed) if failed else ''))
sys.exit(1 if failed else 0)
