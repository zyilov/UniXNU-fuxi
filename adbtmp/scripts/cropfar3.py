from PIL import Image
im = Image.open(r"D:\ai\deepseek\adbtmp\far_zoom2.png")
w,h = im.size
# FAR value is roughly left half after "FAR " ~ x in [0.12,0.38]; test crops
for i,(x0,x1) in enumerate([(0.10,0.42),(0.14,0.40),(0.16,0.38)]):
    c = im.crop((int(w*x0), 0, int(w*x1), h))
    c = c.resize((c.width*2, c.height*2))
    c.save(rf"D:\ai\deepseek\adbtmp\far_c{i}.png")
    print(i, c.size)
