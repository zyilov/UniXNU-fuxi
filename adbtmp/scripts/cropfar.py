from PIL import Image
im = Image.open(r"C:\Users\33799\.local\state\billion-context\retrieve\img\session-ff9c3e47-53af-459e-93b7-ff45ac8d37fb\m06869-61d43276.jpg")
print(im.size)
w,h = im.size
# bottom right area has FAR: crop region around FAR text
im.crop((int(w*0.25), int(h*0.55), int(w*0.75), int(h*0.95))).resize((int(w*0.5*2), int(h*0.4*2))).save(r"D:\ai\deepseek\adbtmp\far_zoom.png")
# split into two lines
im.crop((int(w*0.25), int(h*0.65), int(w*0.85), int(h*0.95))).resize((int(w*0.6*3), int(h*0.3*3))).save(r"D:\ai\deepseek\adbtmp\far_zoom2.png")
