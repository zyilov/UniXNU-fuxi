from PIL import Image
p=r"C:\Users\33799\.dsh\attachments\v1\objects\28\28b11f522bed2168353678c7b19fecc546c576786026e0e771760836180c748a"
im=Image.open(p)
w,h=im.size
# register region: find rows; earlier text bands: 337-558, 574-801, 807-1155, 1156-1602, 1611-1647...
# crop full-width bands and upscale 3x
im.crop((0,330,w,560)).resize((w*3,230*3)).save(r"D:\ai\deepseek\adbtmp\z_band1.png")
im.crop((0,560,w,810)).resize((w*3,250*3)).save(r"D:\ai\deepseek\adbtmp\z_band2.png")
im.crop((0,800,w,1160)).resize((w*3,360*3)).save(r"D:\ai\deepseek\adbtmp\z_band3.png")
