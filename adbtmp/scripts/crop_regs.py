from PIL import Image
p=r"C:\Users\33799\.dsh\attachments\v1\objects\28\28b11f522bed2168353678c7b19fecc546c576786026e0e771760836180c748a"
im=Image.open(p)
w,h=im.size
# register region rows: y~805..1160. Crop x 420..1500 in 3 vertical chunks at 6x
for i,(y0,y1) in enumerate([(800,930),(925,1050),(1040,1165)]):
    c=im.crop((420,y0,1500,y1))
    c=c.resize((c.width*6,c.height*6), Image.LANCZOS)
    c.save(rf"D:\ai\deepseek\adbtmp\reg{i}.png")
    print(i, c.size)
