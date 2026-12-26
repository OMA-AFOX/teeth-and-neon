"""Films the album's songs. python3 render.py sheet static   saves a picture of every shot to /tmp/stage/static.jpg
python3 render.py film static kerosene   makes /tmp/stage/<song>.mp4, 1920 by 1080, 30 frames a second. Needs playwright with chromium, pillow and ffmpeg."""
import base64, functools, http.server, io, os, subprocess, sys, threading, time
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); FPS = 30; TMP = '/tmp/stage'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def page(p, song):
    web = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); threading.Thread(target=web.serve_forever, daemon=True).start(); g = p.chromium.launch().new_page(viewport=dict(width=960, height=540)); g.on('pageerror', lambda e: print('ERROR', e, flush=True)); g.goto(f'http://127.0.0.1:{web.server_port}/video/stage/'); g.wait_for_function('window.film', timeout=20000); g.evaluate(f"film.open('{song}')"); return g
grab = lambda g, f, q=0.93: base64.b64decode(g.evaluate(f'film.jpeg({f},{q})').split(',')[1])
def part(a):
    song, i, f0, f1 = a; out = f'{TMP}/{song}-{i}.mp4'
    with sync_playwright() as p:
        g = page(p, song); g.evaluate(f'film.start({f0})'); ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', out + '.tmp.mp4'], stdin=subprocess.PIPE)
        for f in range(f0, f1): ff.stdin.write(grab(g, f))
        ff.stdin.close(); assert ff.wait() == 0; os.rename(out + '.tmp.mp4', out); return out
def film(song):
    t0 = time.time()
    with sync_playwright() as p: g = page(p, song); shots = g.evaluate('film.shots.map(s => s.a)'); n = g.evaluate('Math.round(film.song.length * 30)')
    import math; half = min((math.ceil(a * FPS - 1e-6) for a in shots), key=lambda f: abs(f - n / 2))
    with ProcessPoolExecutor(2) as ex: parts = list(ex.map(part, [(song, 0, 0, half), (song, 1, half, n)]))
    lst = f'{TMP}/{song}.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in parts)); out = f'{TMP}/{song}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', f'{ROOT}/audio/{song}.mp3', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', out], check=True); [os.remove(x) for x in parts]; print(song, f'{time.time() - t0:.0f}s', f'{os.path.getsize(out) / 1e6:.0f} MB', flush=True)
if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True)
    for song in sys.argv[2:]:
        if sys.argv[1] == 'film': film(song); continue
        from PIL import Image
        with sync_playwright() as p:
            g = page(p, song); S = g.evaluate('film.shots'); ims = [Image.open(io.BytesIO(grab(g, int((s['a'] + (s['b'] - s['a']) * 0.6) * FPS), 0.8))).resize((384, 216)) for s in S]; print(song, len(S), ' '.join(f"{s['a']:.1f}{s['kind'][0]}" for s in S)); sheet = Image.new('RGB', (384 * 5, 216 * -(-len(ims) // 5))); [sheet.paste(im, (i % 5 * 384, i // 5 * 216)) for i, im in enumerate(ims)]; sheet.save(f'{TMP}/{song}.jpg', quality=85)
