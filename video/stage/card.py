"""The album's cover on the experiments page: card-plain.jpg with the title on the floor. python3 video/stage/card.py <out.jpg>"""
import base64, os, sys
import render
from playwright.sync_api import sync_playwright
JS = '''async () => { const im = new Image(); im.src = 'card-plain.jpg'; await im.decode(); await document.fonts.load('900 100px U'); const c = document.createElement('canvas'), W = c.width = 1200, H = c.height = 800, g = c.getContext('2d'), UP = 40, CUT = 702; g.imageSmoothingQuality = 'high';
  g.drawImage(im, 0, UP, W, CUT - UP, 0, 0, W, CUT - UP); g.drawImage(im, 0, CUT, W, H - CUT, 0, CUT - UP, W, H - CUT + UP); // a little less sky, a little more floor
  g.font = '900 100px U'; g.letterSpacing = '-2px'; g.textAlign = 'center'; g.lineJoin = 'round'; const t = 'TEETH & NEON', px = 100 * 1040 / g.measureText(t).width, y = 775; g.font = `900 ${px}px U`; const draw = (col, blur) => { g.save(); g.shadowColor = col; g.shadowBlur = blur; g.fillStyle = '#fff'; g.fillText(t, W / 2, y); g.restore(); };
  g.strokeStyle = '#0d0a18'; g.lineWidth = 20; g.strokeText(t, W / 2, y); draw('#ff2d6f', 34); draw('#ff2d6f', 14); const q = g.createLinearGradient(80, 0, 1120, 0); q.addColorStop(0, '#ffd3e0'); q.addColorStop(0.5, '#ffffff'); q.addColorStop(1, '#d3f7ff'); g.fillStyle = q; g.fillText(t, W / 2, y); return c.toDataURL('image/jpeg', 0.92); }'''
with sync_playwright() as p:
    g = render.page(p, 'static'); open(sys.argv[1], 'wb').write(base64.b64decode(g.evaluate(JS).split(',')[1]))
