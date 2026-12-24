import struct
for name,p in [("toywl", r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img"), ("art", r"D:\ai\deepseek\adbtmp\art\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img")]:
    d=open(p,"rb").read(4096)
    magic, ks, kaddr, rs, raddr, ssize, saddr, tags, psize, hver, osver = struct.unpack_from("<8sIIIIIIIIII", d, 0)
    print(name, magic, "kernel_size", hex(ks), "kaddr", hex(kaddr), "ramdisk", hex(rs), "second", hex(ssize), "hver", hver, "osver", hex(osver))
