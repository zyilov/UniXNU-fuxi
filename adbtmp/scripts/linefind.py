from PIL import Image
import numpy as np
im = Image.open(r'C:\Users\33799\.local\state\billion-context\retrieve\img\session-ff9c3e47-53af-459e-93b7-ff45ac8d37fb\m06537-28b11f52.jpg').convert('L')
a = np.asarray(im).astype(np.float32)
h, w = a.shape
# screen area roughly x 0.18..0.86 of width
sub = a[:, int(w*0.20):int(w*0.80)]
row = (sub > 140).mean(axis=1)
# find bands where row > 0.01
bands = []
inb = False
for y, v in enumerate(row):
    if v > 0.01 and not inb:
        inb = True; y0 = y
    elif v <= 0.01 and inb:
        inb = False
        if y - y0 >= 5:
            bands.append((y0, y))
print(len(bands))
for i, (y0, y1) in enumerate(bands):
    print(i, y0, y1, round(y0/h, 4), round((y1-y0)/h, 4))
