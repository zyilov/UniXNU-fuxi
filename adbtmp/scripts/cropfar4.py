from PIL import Image
im = Image.open(r"C:\Users\33799\.local\state\billion-context\retrieve\img\session-ff9c3e47-53af-459e-93b7-ff45ac8d37fb\m06869-61d43276.jpg")
w,h = im.size
# FAR line is second line, whole width of the text area x from ~0.14 to ~0.75
c = im.crop((int(w*0.10), int(h*0.68), int(w*0.80), int(h*0.99)))
print(c.size)
c.save(r"D:\ai\deepseek\adbtmp\far_full.png")
# also X rows area: take earlier m06868 file
im2 = Image.open(r"C:\Users\33799\.local\state\billion-context\retrieve\img\session-ff9c3e47-53af-459e-93b7-ff45ac8d37fb\m06868-e2451eba.png")
print(im2.size)
