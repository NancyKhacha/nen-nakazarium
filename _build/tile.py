import sys
from PIL import Image
src, out, cols, scale = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
im = Image.open(src).convert('RGB')
# обрезать пустой низ: ищем последнюю строку, отличную от бумаги, выше плеера
w, h = im.size
px = im.load()
paper = (248, 237, 215)
last = h - 1
for y in range(h - 140, 0, -8):
    row = [px[x, y] for x in range(0, w, 37)]
    if any(abs(r - paper[0]) + abs(g - paper[1]) + abs(b - paper[2]) > 30 for r, g, b in row):
        last = y + 8; break
im = im.crop((0, 0, w, last))
im = im.resize((int(w * scale), int(last * scale)), Image.LANCZOS)
w, h = im.size
seg = h // cols + 1
sheet = Image.new('RGB', (w * cols + 10 * (cols - 1), seg), 'white')
for i in range(cols):
    sheet.paste(im.crop((0, i * seg, w, min(h, (i + 1) * seg))), (i * (w + 10), 0))
sheet.save(out)
print(sheet.size, 'высота страницы', last)
