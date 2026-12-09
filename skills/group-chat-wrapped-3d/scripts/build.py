"""Assemble the finished Wrapped from <work_dir>/index.html, vo/ and posts.json, and check it.

  python3 -I build.py <work_dir> [--clips]

1. Writes the voice timings and the phone's posts into index.html (between the VO and POSTS markers). After this,
   index.html + vo/*.mp3 are exactly the files to publish as a Claude artifact (it loads three.js and anime.js from cdnjs).
2. Writes site/ : the same page with its libraries bundled and real Instagram embeds switched on, for the zip and for
   GitHub Pages or any static host. --clips also makes it look for clips/<scene>.mp4 (see references/clip-guide.md).
3. Writes site.zip, and fails loudly on anything that would embarrass: a pasted API key, captions out of step with the
   audio, a lone HUSS, people that do not exist, leftover example content.
"""
import html, json, os, re, shutil, sys, zipfile

args = [a for a in sys.argv[1:] if not a.startswith('--')]
if not args: raise SystemExit(__doc__)
W = args[0]; clips = '--clips' in sys.argv
ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
src = os.path.join(W, 'index.html'); page = open(src, encoding='utf-8').read()
errors, warns = [], []
def inject(page, name, obj):
    a, b = '/*%s-START*/' % name, '/*%s-END*/' % name
    if a not in page or b not in page: errors.append('index.html lost its %s markers; restore  var %s=%s{}%s;' % (name, name, a, b)); return page
    blob = json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return page[:page.index(a) + len(a)] + blob + page[page.index(b):]
tp = os.path.join(W, 'vo', 'timing.json'); VO = json.load(open(tp)) if os.path.exists(tp) else {}
pp = os.path.join(W, 'posts.json'); POSTS = json.load(open(pp)) if os.path.exists(pp) else {}
page = inject(inject(page, 'VO', VO), 'POSTS', POSTS)

people = dict(re.findall(r"(\w+):\{name:'([^']+)'", page[page.find('var PEOPLE='):page.find('var ORDER=')]))
if not people: errors.append('could not read the PEOPLE table')
scenes = []
for tag in re.findall(r'<section class="beat"[^>]*>', page):
    at = {k: html.unescape(v) for k, v in re.findall(r'data-([\w-]+)="([^"]*)"', tag)}; scenes.append(at)
    sid = at.get('id', '?'); cap = at.get('cap', ''); more = at.get('more', '')
    n = cap.count('HUSS!')
    if n not in (0, 3) or re.search(r'HUSS!', more): errors.append('%s: the chant is always exactly three HUSS! in the hook line (found %d)' % (sid, n))
    if not cap: errors.append('%s: no data-cap hook line' % sid)
    for k in [x.strip() for x in at.get('cast', '').split(',') if x.strip()]:
        if k not in people: errors.append('%s: data-cast names %r, who is not in PEOPLE (%s)' % (sid, k, ', '.join(people)))
    v = VO.get(sid)
    if v:
        if len(v['t']) != len(cap.split(' ')): errors.append('%s: hook line changed since it was recorded; rerun voice.py' % sid)
        if more and not v.get('b'): warns.append('%s: card narration not recorded' % sid)
        if v.get('b') and len(v['b']['t']) != len(more.split(' ')): errors.append('%s: card narration changed since it was recorded; rerun voice.py' % sid)
        for f in [sid + '.mp3'] + ([sid + '_b.mp3'] if v.get('b') else []):
            if not os.path.exists(os.path.join(W, 'vo', f)): errors.append('vo/%s is missing' % f)
ids = [s.get('id') for s in scenes]
if len(set(ids)) != len(ids): errors.append('duplicate scene ids: %s' % ', '.join(sorted({i for i in ids if ids.count(i) > 1})))
silent = [i for i in ids if i not in VO]
if VO and silent: warns.append('no voice for: %s' % ', '.join(silent))
if not VO: warns.append('no voice at all (vo/timing.json missing): captions will run on a timer, silently')
for k in set(re.findall(r'data-p="([^"]+)"', page)) | set(re.findall(r'var\(--(\w+)\)', page)) - {'gold', 'muted', 'paper', 'panel', 'ink', 'display', 'mono', 'c', 'v', 'body'}:
    if k not in people and re.search(r'data-p="%s"|--c:var\(--%s\)' % (k, k), page): errors.append('colour for %r is used but that person is not in PEOPLE' % k)
for s in POSTS:
    if s not in ids: warns.append('posts.json has scene %r, which is not in the page' % s)
if not POSTS: warns.append('no posts.json: the phone stays hidden')
sets = set(re.findall(r'(?m)^\s*(\w+)\s*:\s*function\s*\(\s*g\s*\)', page[page.find('var SETS='):]))
for s in scenes:
    if (s.get('set') or s.get('id')) not in sets: errors.append('scene %s has no 3D set: add SETS.%s or point data-set at an existing one' % (s.get('id'), s.get('id')))
EXAMPLE = {'Maya', 'Leo', 'Priya', 'Sam', 'Nora', 'Theo', 'Cy'} - set(people.values())
body = page[page.find('<main'):page.find('</main>')]
left = sorted(n for n in EXAMPLE if re.search(r'\b%s\b' % n, body))
if left or 'the squad' in body: warns.append('example content from the template is still in the page (%s): every scene should be rewritten from this chat\'s numbers' % ', '.join(left + (['"the squad"'] if 'the squad' in body else [])))
tpl = open(os.path.join(ASSETS, 'template', 'index.html'), encoding='utf-8').read()
nums = lambda t: tuple(re.findall(r'\d[\d,.]*', t))
tpl_nums = {nums(html.unescape(m)) for m in re.findall(r'data-more="([^"]*)"', tpl)}
stale = [s.get('id') for s in scenes if len(nums(s.get('more', ''))) >= 3 and nums(s.get('more', '')) in tpl_nums]
if stale: warns.append('these scenes still carry the template\'s example numbers, not this chat\'s: %s' % ', '.join(stale))
if 'SHORTCODE' in body: warns.append('placeholder Instagram links (SHORTCODE) are still in the cards')
secret = re.compile(r'sk_[0-9a-f]{32,}|xi-api-key|x-api-key')
envs = [os.environ.get(k) for k in ('SC_KEY', 'EL_KEY') if os.environ.get(k)]
def leaks(text): return bool(secret.search(text)) or any(e in text for e in envs)
if leaks(page): errors.append('an API key appears inside index.html; remove it before anything is published')

if errors:
    print('NOT BUILT. Fix these first:'); [print('  -', e) for e in errors]; [print('  (warning)', w) for w in warns]; sys.exit(1)
open(src, 'w', encoding='utf-8').write(page)
site = os.path.join(W, 'site'); shutil.rmtree(site, ignore_errors=True); os.makedirs(os.path.join(site, 'vo'))
cdn = re.compile(r'<script src="https://cdnjs\.cloudflare\.com/ajax/libs/three\.js/[^"]+"></script>\s*<script src="https://cdnjs\.cloudflare\.com/ajax/libs/animejs/[^"]+"></script>')
if not cdn.search(page): sys.exit('index.html no longer loads three.js and anime.js from cdnjs in the expected two script tags.')
flags = 'window.WRAPPED_EMBED=true; /* real Instagram embeds in the phone */' + (' window.WRAPPED_CLIPS=true; /* look for clips/<scene>.mp4 */' if clips else '')
open(os.path.join(site, 'index.html'), 'w', encoding='utf-8').write(cdn.sub(lambda m: '<script>%s</script>\n<script src="three.min.js"></script>\n<script src="anime.umd.min.js"></script>' % flags, page))
for f in ('three.min.js', 'anime.umd.min.js', 'anime-LICENSE.md'): shutil.copyfile(os.path.join(ASSETS, f), os.path.join(site, f))
n = 0
for f in sorted(os.listdir(os.path.join(W, 'vo')) if os.path.isdir(os.path.join(W, 'vo')) else []):
    if f.endswith('.mp3'): shutil.copyfile(os.path.join(W, 'vo', f), os.path.join(site, 'vo', f)); n += 1
open(os.path.join(site, '.nojekyll'), 'w').close()
if clips: os.makedirs(os.path.join(site, 'clips'), exist_ok=True)
title = re.search(r'<title>([^<]*)</title>', page)
open(os.path.join(site, 'README.txt'), 'w').write('%s\n\nOpen index.html in a browser, or put this folder on any static host (GitHub Pages, Netlify, ...).\nThe phone at the side shows real Instagram embeds, which need the page to be online.\nVoice generated with ElevenLabs. 3D with three.js, motion with anime.js (both MIT).\n' % (title.group(1) if title else 'Group chat wrapped'))
zp = os.path.join(W, 'site.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(site):
        for f in files: z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), site))
print('built: %d scenes, %d voice clips, %d scenes with phone posts' % (len(scenes), n, sum(1 for v in POSTS.values() if v)))
print('  artifact files: %s + vo/*.mp3' % src)
print('  site folder:    %s   (zip: %s, %.1f MB)' % (site, zp, os.path.getsize(zp) / 1e6))
[print('  (warning)', w) for w in warns]
