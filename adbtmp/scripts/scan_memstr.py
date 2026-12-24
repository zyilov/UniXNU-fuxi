import re
files = {
 "boot":"D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\boot\\boot.img",
 "kernel":"D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\kernel\\kernel.macho",
 "payload":"D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\payload\\payload.img",
}
pats=[b"memory@80000000",b"dram-base",b"dram-size",b"dram-base-size",b"dram_data",b"root-matching",b"memory-size",b"darwinboot",b"ARM64"]
for name,p in files.items():
    d=open(p,"rb").read()
    print("==",name,len(d))
    for pat in pats:
        idxs=[m.start() for m in re.finditer(re.escape(pat),d)]
        if idxs: print("  ",pat,len(idxs),idxs[:12])
