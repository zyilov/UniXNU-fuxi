from PIL import Image
import numpy as np
im = Image.open(r"C:\Users\33799\.local\state\billion-context\retrieve\img\session-ff9c3e47-53af-459e-93b7-ff45ac8d37fb\m06869-61d43276.jpg").convert("L")
a = np.array(im)
print(a.shape)
# Find FAR line: second row of pairs. Crop region containing "FAR ..." known from far_full: y range 0.68..0.99 of the 6000x520 => in full im height 520, y about 350..515
sub = a[370:520, :]
# binarize
b = (sub > 110).astype(np.uint8)
cols = b.sum(axis=0)
# find runs of columns with ink
runs=[]; inrun=False
for x,v in enumerate(cols):
    if v>2 and not inrun: st=x; inrun=True
    elif v<=2 and inrun: runs.append((st,x)); inrun=False
print("num runs", len(runs))
print([(s,e,e-s) for s,e in runs][:80])
