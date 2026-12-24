import struct
paths = {
 "toywl_boot": r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img",
 "art_boot": r"D:\ai\deepseek\adbtmp\art\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img",
}
for fn,p in paths.items():
    data=open(p,"rb").read()
    print("==",fn,len(data))
    for needle in [b"DRAM bank", b"Xiaomi 13", b"12 GB", b"8 GB", b"16 GB"]:
        pos=0; hits=[]
        while True:
            i=data.find(needle,pos)
            if i<0: break
            hits.append(hex(i)); pos=i+1
        print(needle, hits[:10], "count", len(hits))
    # dump strings around DRAM bank
    for i in [m for m in range(len(data)) if data.startswith(b"DRAM bank", m)][:5]:
        chunk=data[max(0,i-64):i+160]
        print(hex(i), chunk[:220])
