b=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img","rb").read()
p=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\payload\payload.img","rb").read()
k=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\kernel\kernel.macho","rb").read()
def find(hay,needle,limit=5):
    out=[]; start=0
    while len(out)<limit:
        i=hay.find(needle,start)
        if i<0: break
        out.append(i); start=i+1
    return out
# unique needle from payload start (first 32 bytes)
print("payload start in boot:", find(b,p[:32]))
print("payload mid in boot:", find(b,p[1000000:1000032]))
print("kernel start in boot:", find(b,k[:32]))
print("kernel start in payload:", find(p,k[:32]))
print("kernel mid in payload:", find(p,k[1000000:1000032]))
print("kernel mid in boot:", find(b,k[1000000:1000032]))
# FVH offsets
for name,d in [("boot",b),("payload",p)]:
    out=find(d,b"_FVH",50)
    print(name,"FVH count",len(out),out[:20])
