from PIL import Image
p=r"C:\Users\33799\.dsh\attachments\v1\objects\28\28b11f522bed2168353678c7b19fecc546c576786026e0e771760836180c748a"
im=Image.open(p)
print(im.size)
# top third band
w,h=im.size
im.crop((0,int(h*0.0),w,int(h*0.30))).resize((w*2,int(h*0.30)*2)).save(r"D:\ai\deepseek\adbtmp\z_video_top.png")
im.crop((0,0,w,int(h*0.16))).resize((w*2,int(h*0.16)*2)).save(r"D:\ai\deepseek\adbtmp\z_video_top1.png")
