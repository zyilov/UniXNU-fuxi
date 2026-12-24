import struct, re
p1=r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img"
p2=r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\payload\payload.img"
for tag,p in [("BOOT",p1),("PAYLOAD",p2)]:
    d=open(p,"rb").read()
    print("==",tag,len(d))
    if tag=="BOOT":
        # parse android boot img
        magic=d[:8]; ksize,=struct.unpack("<I",d[8:12]); kaddr,=struct.unpack("<I",d[12:16])
        rsize,=struct.unpack("<I",d[16:20]); raddr,=struct.unpack("<I",d[20:24])
        ssize,=struct.unpack("<I",d[24:28]); saddr,=struct.unpack("<I",d[28:32])
        tsize,=struct.unpack("<I",d[32:36]); psize,=struct.unpack("<I",d[36:40]); osv,=struct.unpack("<I",d[40:44])
        print(" magic",magic,"ksize",ksize,"kaddr",hex(kaddr),"rsize",rsize,"raddr",hex(raddr),"second",ssize,"pagesize",psize,"osver",osv)
        print(" header ver?", d[40:44].hex(), "extra", d[44:48].hex())
        pagesize=4096
        kpages=(ksize+pagesize-1)//pagesize
        rpages=(rsize+pagesize-1)//pagesize
        spages=(ssize+pagesize-1)//pagesize
        print(" kernel starts", pagesize, "ends", pagesize+kpages*pagesize, "ramdisk starts", pagesize+kpages*pagesize, "ends", pagesize+(kpages+rpages)*pagesize, "second", pagesize+(kpages+rpages)*pagesize)
        # find FVH
        for m in re.finditer(rb"_FVH",d):
            o=m.start()
            print(" FVH",o, "len", (len(d)-o))
    # property scan
    for key in [b"dram-base",b"dram-size",b"darwinboot-memory-size"]:
        for m in re.finditer(re.escape(key),d):
            o=m.start()
            tail=d[o:o+32]
            pad=tail[len(key):]
            # find first nonzero after key
            print(f"  {tag} {key.decode()} at {o}: next32={tail[8:32].hex()}")
