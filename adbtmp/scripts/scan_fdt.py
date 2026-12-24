import mmap, os, re
files = {
 "boot":"D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\boot\\boot.img",
 "kernel":"D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\kernel\\kernel.macho",
 "payload":"D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\payload\\payload.img",
}
for name,p in files.items():
    if not os.path.exists(p):
        print(name,"missing",p); continue
    data = open(p,"rb").read()
    print("==",name,len(data))
    for pat,label in [(b"\xd0\x0d\xfe\xed","FDT"),(b"darwinboot-memory","str-darwinboot-memory"),(b"darwinboot","str-darwinboot"),(b"owned-memory","owned-memory"),(b"memory@80000000","memnode"),(b"vermeer-root","vermeer")]:
        idxs=[m.start() for m in re.finditer(re.escape(pat),data)]
        print("  ",label,len(idxs),idxs[:10])
