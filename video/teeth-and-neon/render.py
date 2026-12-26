"""Films it. python3 render.py sheet 0 1.5 3 ...   one contact sheet of small frames (/tmp/tn/sheet.jpg)
python3 render.py stills 1.0 5.2 ...   full-size frames     python3 render.py film out.mp4   everything, with the song
Finished shots stay in /tmp/tn: with --keep they are used again, so after changing a shot delete its file there and run with --keep."""
import base64, functools, http.server, math, os, subprocess, sys, threading, time
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); FPS = 30; KEEP = '--keep' in sys.argv; TMP = '/tmp/tn'; SONG = os.path.join(ROOT, 'audio', 'teeth-and-neon.mp3')
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def page(p):
    web = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); threading.Thread(target=web.serve_forever, daemon=True).start(); b = p.chromium.launch(); g = b.new_page(viewport=dict(width=960, height=540)); g.on('pageerror', lambda e: print('ERROR', e)); g.on('console', lambda m: print(m.text) if m.type == 'error' else 0); g.goto(f'http://127.0.0.1:{web.server_port}/video/teeth-and-neon/'); g.wait_for_function('window.film', timeout=20000); return g
grab = lambda g, t, how='jpeg': base64.b64decode(g.evaluate(f'film.{how}({t})').split(',')[1])
def part(a):
    i, f0, f1 = a; out = f'{TMP}/{i:02d}.mp4'
    if KEEP and os.path.exists(out): return out
    with sync_playwright() as p:
        g = page(p); ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', out + '.tmp.mp4'], stdin=subprocess.PIPE)
        for f in range(f0, f1): ff.stdin.write(grab(g, f / FPS))
        ff.stdin.close(); assert ff.wait() == 0; os.rename(out + '.tmp.mp4', out); print(i, 'done', flush=True); return out
if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True); how, rest = sys.argv[1], [x for x in sys.argv[2:] if x != '--keep']
    if how in ('sheet', 'stills'):
        with sync_playwright() as p:
            g = page(p); names = []; t0 = time.time()
            for t in rest: n = f'{TMP}/{how[:2]}{float(t):06.2f}.jpg'; open(n, 'wb').write(grab(g, float(t), 'small' if how == 'sheet' else 'jpeg')); names.append(n)
            print(f'{(time.time() - t0) / len(rest):.2f}s a frame')
        if how == 'sheet': subprocess.run(['montage', '-label', '%t', *names, '-tile', '5x', '-geometry', '+3+3', f'{TMP}/sheet.jpg'], check=True)
    else:
        with sync_playwright() as p: g = page(p); shots, end, start = g.evaluate('[film.SHOTS, film.END, film.FROM]')
        cuts = [math.ceil(s * FPS - 1e-6) for s in shots] + [round(end * FPS)]
        with ProcessPoolExecutor(2) as ex: parts = list(ex.map(part, [(i, a, b) for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]))
        open(f'{TMP}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); n = cuts[-1] / FPS
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{start:.4f}', '-t', f'{n:.4f}', '-i', SONG, '-af', f'afade=t=in:d=0.25,afade=t=out:st={n - 0.9:.3f}:d=0.85', '-ar', '44100', f'{TMP}/song.wav'], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-i', f'{TMP}/song.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', rest[0]], check=True); print(rest[0])
