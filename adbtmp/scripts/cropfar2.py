from PIL import Image
p = r"D:\ai\deepseek\adbtmp\far_zoom2.png"
im = Image.open(p)
w,h = im.size
print(w,h)
# crop FAR value only: left 40%
im.crop((int(w*0.36), 0, int(w*0.62), h)).save(r"D:\ai\deepseek\adbtmp\far_val.png")
