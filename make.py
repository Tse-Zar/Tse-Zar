import base64, pathlib
from collections import deque
from PIL import Image

SRC = pathlib.Path("assets/girl_raw.png")
OUT = pathlib.Path("assets/girl.png")
TPL = pathlib.Path("assets/header.svg")
DST = pathlib.Path("assets/header.svg")

im = Image.open(SRC).convert("RGBA")
w, h = im.size
px = im.load()

def bg(c):
    r, g, b, a = c
    return a > 0 and r > 235 and g > 235 and b > 235

seen = bytearray(w * h)
dq = deque([(x, y) for x in range(w) for y in (0, h - 1)] +
           [(x, y) for y in range(h) for x in (0, w - 1)])
for x, y in dq:
    seen[y * w + x] = 1
while dq:
    x, y = dq.popleft()
    if not bg(px[x, y]):
        continue
    px[x, y] = (0, 0, 0, 0)
    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx]:
            seen[ny * w + nx] = 1
            dq.append((nx, ny))

bbox = im.getbbox()
if bbox:
    im = im.crop(bbox)
nh = 428                      # ~214px на баннере × 2 для ретины
im = im.resize((round(w * nh / h), nh), Image.LANCZOS)
im.save(OUT, optimize=True)

DST.write_text(TPL.read_text().replace(
    "__GIRL__", base64.b64encode(OUT.read_bytes()).decode()))
print("ok:", OUT.stat().st_size, "->", DST.stat().st_size, "bytes")