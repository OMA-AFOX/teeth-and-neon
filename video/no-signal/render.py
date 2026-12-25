"""Films it. python3 render.py stills 1.0 5.2 ...   or   python3 render.py film out.mp4 <song.mp3>   (the whole song, about 20 minutes on two cores)
cut30 in place of film makes the first 30-second cut. Finished shots stay in /tmp/film/full: with --keep they are used again, so after changing a shot delete its file there and run with --keep."""
import base64, functools, http.server, os, subprocess, sys, threading
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); FPS = 30; SHORT = 'cut30' in sys.argv; KEEP = '--keep' in sys.argv; TMP = '/tmp/film/' + ('short' if SHORT else 'full')
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def page(p):
    web = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); threading.Thread(target=web.serve_forever, daemon=True).start(); b = p.chromium.launch(); g = b.new_page(viewport=dict(width=960, height=540)); g.on('pageerror', lambda e: print('ERROR', e)); g.on('console', lambda m: print(m.text) if m.type == 'error' else 0); g.goto(f'http://127.0.0.1:{web.server_port}/video/no-signal/' + ('?cut=30' if SHORT else '')); g.wait_for_function('window.film', timeout=20000); return g
grab = lambda g, t: base64.b64decode(g.evaluate(f'film.jpeg({t})').split(',')[1])
def part(a):
    i, f0, f1 = a; out = f'{TMP}/{i:02d}.mp4'
    if KEEP and os.path.exists(out): return out
    with sync_playwright() as p:
        g = page(p); ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', out + '.tmp.mp4'], stdin=subprocess.PIPE)
        for f in range(f0, f1): ff.stdin.write(grab(g, f / FPS))
        ff.stdin.close(); assert ff.wait() == 0; os.rename(out + '.tmp.mp4', out); print(i, 'done', flush=True); return out
if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True)
    if sys.argv[1] == 'stills':
        with sync_playwright() as p:
            g = page(p)
            for t in sys.argv[2:]: open(f'{TMP}/s{float(t):05.2f}.jpg', 'wb').write(grab(g, float(t)))
    else:
        out, song = sys.argv[2:4]
        with sync_playwright() as p: g = page(p); shots = g.evaluate('film.SHOTS'); end = g.evaluate('film.END')
        import math; cuts = [math.ceil(s * FPS - 1e-6) for s in shots] + [round(end * FPS)]
        with ProcessPoolExecutor(2) as ex: parts = list(ex.map(part, [(i, a, b) for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]))
        open(f'{TMP}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); B = 1.37945
        # the same edit as EDIT in film.js, with 25 ms joins
        cut = lambda n, a, l: f'[0:a]atrim={a - 0.0125:.4f}:{a + l + 0.0125:.4f},asetpts=PTS-STARTPTS[{n}]'
        af = ';'.join([cut('a', 11.019, B * 4), cut('b', 38.607, B * 4), f'[0:a]atrim={44.125 - 0.0125}:{44.125 + end - B * 8:.4f},asetpts=PTS-STARTPTS[c]', '[a][b]acrossfade=d=0.025:c1=tri:c2=tri[ab]', f'[ab][c]acrossfade=d=0.025:c1=tri:c2=tri,atrim=start=0.0125,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={end - 1.7}:d=1.6[o]'])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', song, *(['-filter_complex', af, '-map', '[o]'] if SHORT else []), '-ar', '44100', f'{TMP}/song.wav'], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-i', f'{TMP}/song.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True); print(out)
