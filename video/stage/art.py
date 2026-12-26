"""Saves the channel's pictures: python3 video/stage/art.py <folder>"""
import base64, json, os, sys
import render
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; [os.makedirs(f'{OUT}/{d}', exist_ok=True) for d in ('Channel', 'Thumbnails')]; FILES = {k: v['file'] for k, v in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../youtube/songs.json'))['songs'].items()}
with sync_playwright() as p:
    g = render.page(p, 'static'); g.goto(g.url + 'art.html'); g.wait_for_function('window.art', timeout=30000)
    save = lambda name, k, a='': open(f'{OUT}/{name}', 'wb').write(base64.b64decode(g.evaluate(f"art.get('{k}', '{a}')").split(',')[1]))
    save('Channel/Profile picture.png', 'avatar'); save('Channel/Banner.jpg', 'banner'); save('Channel/Watermark.png', 'mark')
    if '--guide' in sys.argv: save('banner-guide.jpg', 'banner', 'guide')
    for s in FILES: save(f'Thumbnails/{FILES[s]}.jpg', 'noSignal' if s == 'no-signal' else 'thumb', s)
