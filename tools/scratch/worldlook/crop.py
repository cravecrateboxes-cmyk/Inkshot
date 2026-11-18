import sys
from PIL import Image
# crop.py <sbs dir> name x y w h [scale] -> v_crop.jpg (left ref, right godot)
d, n, x, y, w, h = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); k = float(sys.argv[7]) if len(sys.argv) > 7 else 2
im = Image.open(f'{d}/{n}.jpg')
a = im.crop((x, y, x + w, y + h)); b = im.crop((x + 1280, y, x + w + 1280, y + h))
W, H = int(w * k), int(h * k)
o = Image.new('RGB', (W * 2 + 8, H), (255, 0, 255)); o.paste(a.resize((W, H), Image.LANCZOS), (0, 0)); o.paste(b.resize((W, H), Image.LANCZOS), (W + 8, 0)); o.save(sys.argv[8] if len(sys.argv) > 8 else 'v_crop.jpg', quality=93)
