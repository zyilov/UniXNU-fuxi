import struct
p = r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img"
d = open(p,"rb").read()
# ANDROID! header: kernel_size 0xbc01000, page 4096, kernel starts at 4096
k0 = 4096
k1 = k0 + 0xbc01000
print("kernel", hex(k0), hex(k1))
seg = d[k0:k1]
for s in [b"darwinboot-memory", b"owned_memory", b"memory"]:
    idxs=[]; i=0
    while True:
        i=seg.find(s,i)
        if i<0: break
        idxs.append(i); i+=1
    print(s, [hex(x) for x in idxs[:20]], len(idxs))
