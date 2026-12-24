d=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img","rb").read()
pl=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\payload\payload.img","rb").read()
print("boot",len(d),"payload",len(pl))
idx=d.find(pl[:64])
print("payload start in boot:",hex(idx) if idx>=0 else idx)
# find where payload.img appears in boot
i=d.find(pl[:4096])
print("4096 match:",hex(i) if i>=0 else i)
# len diff
print("kernel_size",hex(0xbc01000),"payloadlen",len(pl))
km=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\kernel\kernel.macho","rb").read()
print("kernel.macho in boot:",hex(d.find(km[:4096])), "len", len(km))
# also check the FV areas
