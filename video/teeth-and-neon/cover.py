"""python3 cover.py <folder>: card.jpg for the experiments page, poster.jpg for the watch page"""
import base64, sys
from playwright.sync_api import sync_playwright
from render import page
with sync_playwright() as p:
    g = page(p); g.add_script_tag(type='module', url='./cover.js'); g.wait_for_function('window.film.cover')
    for n, a in (('card', '1200, 800'), ('poster', '1920, 1080, { play: false }')): open(f'{sys.argv[1]}/{n}.jpg', 'wb').write(base64.b64decode(g.evaluate(f'film.cover({a})').split(',')[1]))
