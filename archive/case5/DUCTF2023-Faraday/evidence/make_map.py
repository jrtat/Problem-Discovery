from PIL import Image, ImageDraw
import math, os

d = r'D:\DSH\final_task_find_problem\DUCTF2023-Faraday\evidence\tiles'
files = [f for f in os.listdir(d) if f.endswith('.jpg')]
xs = sorted({int(f.split('_')[1]) for f in files})
ys = sorted({int(f.split('_')[2].split('.')[0]) for f in files})
w = h = 256
out = Image.new('RGB', (w * len(xs), h * len(ys)))
for f in files:
    p = f.split('_')
    x = int(p[1]); y = int(p[2].split('.')[0])
    im = Image.open(os.path.join(d, f)).convert('RGB')
    out.paste(im, ((x - xs[0]) * w, (y - ys[0]) * h))

# pixel position of the target inside the mosaic
z = 15
lat, lon = -36.4498207, 146.4307814
n = 2 ** z
fx = (lon + 180) / 360 * n
lat_rad = math.radians(lat)
fy = (1 - math.log(math.tan(lat_rad) + 1 / math.cos(lat_rad)) / math.pi) / 2 * n
px = (fx - xs[0]) * w
py = (fy - ys[0]) * h
print('mosaic', out.size, 'pixel', round(px, 1), round(py, 1))

dr = ImageDraw.Draw(out)
r = 18
dr.ellipse([px - r, py - r, px + r, py + r], outline=(255, 0, 0), width=4)
dr.line([px - 50, py, px - 25, py], fill=(255, 0, 0), width=3)
dr.line([px + 25, py, px + 50, py], fill=(255, 0, 0), width=3)
dr.line([px, py - 50, px, py - 25], fill=(255, 0, 0), width=3)
dr.line([px, py + 25, px, py + 50], fill=(255, 0, 0), width=3)
p = r'D:\DSH\final_task_find_problem\DUCTF2023-Faraday\evidence\14_milawa_satellite_marked.png'
out.save(p)
print('saved', p)
