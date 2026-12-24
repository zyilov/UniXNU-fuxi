import struct
d=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img","rb").read()
# pattern: find "dram-base" name record and back up to find node header: property list starts with count; find preceding bytes plausibly count+children
i=d.find(b"dram-base")
print("name at",hex(i))
# preceding record: value bytes then name etc. Let's print 96 bytes before
print(d[i-96:i+40])
# The first property (dram-base) means node properties start at i, so node header at i-8 (props,children)
for k in range(i-24,i):
    p,c=struct.unpack_from("<II", d, k)
    if p<10 and c<10:
        print("cand hdr",hex(k),"props",p,"children",c)
