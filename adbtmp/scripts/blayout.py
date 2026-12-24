import struct
p=r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img"
d=open(p,"rb").read()
print("size", len(d))
print("magic", d[:8])
ks=struct.unpack_from("<I", d, 8)[0]
print("kernel_size", ks, hex(ks))
rs=struct.unpack_from("<I", d, 16)[0]
print("ramdisk_size", rs, hex(rs))
ss=struct.unpack_from("<I", d, 24)[0]
print("second_size", ss)
print("page_size", struct.unpack_from("<I", d, 36)[0])
print("header_version", struct.unpack_from("<I", d, 40)[0])
pg=4096
k=pg; r=pg+((ks+pg-1)//pg)*pg
print("kernel region", hex(k), hex(k+ks))
print("ramdisk region", hex(r), hex(r+rs))
s=r+((rs+pg-1)//pg)*pg
print("second region", hex(s), hex(s+ss))
for off in [0x1db3bcc, 0x1db5d14]:
    print(hex(off), "in kernel" if k<=off<k+ks else ("in ramdisk" if r<=off<r+rs else ("in second" if s<=off<s+ss else "other")))
# dump around 0x1db3bc0
print(d[0x1db3bc0:0x1db3c20])
print(d[0x1db5d00:0x1db5d40])
