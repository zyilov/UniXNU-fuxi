import struct
d=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img","rb").read()
# find big-endian 0x8c0000000 and 0x200200000
pat = struct.pack(">Q", 0x8C0000000)
pat2 = struct.pack(">Q", 0x200200000)
patLE = struct.pack("<Q", 0x8C0000000)
patLE2 = struct.pack("<Q", 0x200200000)
for name,p in [("BE base",pat),("BE size",pat2),("LE base",patLE),("LE size",patLE2)]:
    i=0; hits=[]
    while True:
        i=d.find(p,i)
        if i<0: break
        hits.append(hex(i)); i+=1
    print(name, len(hits), hits[:20])
# inspect around DRAM bank 1 string
s = d.find(b"DRAM bank 1")
print("DRAM bank 1 str at", hex(s))
print(d[s-32:s+128].hex())
print(repr(d[s-16:s+96]))
