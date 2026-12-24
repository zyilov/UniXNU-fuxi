import mmap
base=r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi"
files={"boot.img":base+r"\boot\boot.img","payload.img":base+r"\payload\payload.img","kernel.macho":base+r"\kernel\kernel.macho","kernel.json":base+r"\kernel\kernel.json"}
for name,p in files.items():
    d=open(p,"rb").read()
    print("==",name,len(d))
    for key in [b"dram-base", b"darwinboot-memory-size", b"memory@80000000", b"dram-size", b"ADT", b"DarwinBoot"]:
        pos=[]; i=0
        while True:
            i=d.find(key,i)
            if i<0 or len(pos)>=6: break
            pos.append(hex(i)); i+=1
        print("  ",key.decode(),pos)
