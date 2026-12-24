"""Looks at the album the way a visitor would: python3 studio/eleven/look.py [--preview] [--phone] [song ids]
Stops each song in the middle of a line in every section and saves one sheet of pictures per song to /tmp/look. Also reports lines that run too long, and any errors.
Needs: pip install playwright pillow, then playwright install chromium"""
import functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); args = sys.argv[1:]; phone, preview, ids = '--phone' in args, '--preview' in args, [a for a in args if a[:2] != '--']
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
web = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); threading.Thread(target=web.serve_forever, daemon=True).start(); at = f'http://127.0.0.1:{web.server_port}/'; os.makedirs('/tmp/look', exist_ok=True)
FAKE = "() => { window.__t = 0; const P = HTMLMediaElement.prototype; for (const [k, v] of [['currentTime', () => window.__t], ['paused', () => false], ['ended', () => false]]) Object.defineProperty(P, k, { get: v, set() {} }); P.play = async () => {}; P.load = () => {}; }"
with sync_playwright() as p:
    b = p.chromium.launch(); size = dict(width=390, height=844) if phone else dict(width=1280, height=800); page = b.new_page(viewport=size); errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.add_init_script(f'({FAKE})()')
    if preview: page.route('**/album.js', lambda r: r.fulfill(path=os.path.join(ROOT, 'album-preview.js'), content_type='text/javascript'))
    page.goto(at); A = page.evaluate("import('./album.js').then((m) => m.ALBUM.map(({ e, lo, ...a }) => a))")
    for a in A:
        if ids and a['id'] not in ids: continue
        page.goto(f'{at}#{a["id"]}'); page.reload(); page.evaluate('() => { __tn.songs(false); document.body.classList.add("playing"); }'); pics = []
        for k, s in enumerate(a['secs']):
            L = [w for w in a['words'] if w['s'] == k and not w.get('back')]; w = L[len(L) // 2] if L else None; t = (w['t'] + w['e']) / 2 if w else s[3] + 1
            page.evaluate(f'() => {{ window.__t = {t}; }}'); page.wait_for_timeout(700); pics.append(Image.open(io.BytesIO(page.screenshot(type='jpeg', quality=80))).convert('RGB').resize((size['width'] // 2, size['height'] // 2)))
        for w in a['words']:
            if w.get('back'): continue
            page.evaluate(f'() => {{ window.__t = {(w["t"] + w["e"]) / 2}; }}'); page.wait_for_timeout(20); got = page.evaluate("() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => { const l = document.getElementById('line'), q = l.getBoundingClientRect(); r([l.textContent, Math.round(q.height / parseFloat(getComputedStyle(l).lineHeight)), q.left < 0 || q.right > innerWidth, l.scrollWidth > l.clientWidth + 1]); })))")
            if got[0].replace('\u2019', "'") != w['text'].replace('\u2019', "'"): print(f'{a["id"]} {w["t"]}s: shows "{got[0]}" instead of "{w["text"]}"')
            if got[1] > 3 or got[2] or got[3]: print(f'{a["id"]} {w["t"]}s: too long, {got[1]} rows: {w["text"]}')
        n = 7 if phone else 4; W, H = pics[0].size; sheet = Image.new('RGB', (n * W, -(-len(pics) // n) * H)); [sheet.paste(x, (i % n * W, i // n * H)) for i, x in enumerate(pics)]; f = f'/tmp/look/{a["id"]}{"-phone" if phone else ""}.jpg'; sheet.save(f, quality=78); print(f, [s[0] for s in a['secs']])
    print('errors:', errs or 'none'); b.close()
