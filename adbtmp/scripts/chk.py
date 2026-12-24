from PIL import Image
import os
src = r"C:\Users\33799\.local\state\billion-context\retrieve\img\session-ff9c3e47-53af-459e-93b7-ff45ac8d37fb\m06537-28b11f52.jpg"
print(os.path.exists(src))
im = Image.open(src)
print(im.size)
