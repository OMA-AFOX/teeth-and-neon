"""Builds the upload page: python3 video/youtube/page.py <kit folder> <out.html>"""
import base64, io, json, os, sys
from PIL import Image
K, OUT = sys.argv[1:3]; kit = json.load(open(f'{K}/kit.json')); uri = lambda im, q: 'data:image/jpeg;base64,' + base64.b64encode((lambda b: (im.save(b, 'JPEG', quality=q), b.getvalue())[1])(io.BytesIO())).decode()
thumbs = {s['id']: uri(Image.open(f"{K}/Thumbnails/{s['no']}.jpg").resize((600, 338), Image.LANCZOS), 82) for s in kit['songs']}; ban = Image.open(f'{K}/Channel/Banner.jpg').crop((390, 500, 2170, 950)).resize((1600, 404), Image.LANCZOS); j = lambda x: json.dumps(x, ensure_ascii=False).replace('</', '<\\/')
h = open(os.path.dirname(os.path.abspath(__file__)) + '/page.html').read().replace('__BANNER__', uri(ban, 86)).replace('__KIT__', j(kit)).replace('__THUMBS__', j(thumbs)); open(OUT, 'w').write(h); print(len(h))
