from PIL import Image
p=r"C:\Users\33799\.dsh\attachments\v1\objects\28\28b11f522bed2168353678c7b19fecc546c576786026e0e771760836180c748a"
im=Image.open(p)
# crop specific lines: top text around y 0..330; registers around y 800..930
im.crop((380,0,1500,340)).resize((1120*4,340*4), Image.LANCZOS).save(r"D:\ai\deepseek\adbtmp\top4x.png")
im.crop((380,795,1500,935)).resize((1120*6,140*6), Image.LANCZOS).save(r"D:\ai\deepseek\adbtmp\reg_a.png")
im.crop((900,795,1750,935)).resize((850*6,140*6), Image.LANCZOS).save(r"D:\ai\deepseek\adbtmp\reg_b.png")
