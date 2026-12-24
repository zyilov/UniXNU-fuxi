import re
files = {
 "boot":"D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\boot\\boot.img",
 "kernel":"D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\kernel\\kernel.macho",
 "payload":"D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\payload\\payload.img",
}
for name,p in files.items():
    data=open(p,"rb").read()
    print("==",name)
    for pat in [b"unique-chip-id",b"serial-number",b"model-number",b"target-type",b"darwinboot-memory-size",b"platform-name",b"regulatory-model-number",b"board-id",b"ADT"]:
        idxs=[m.start() for m in re.finditer(re.escape(pat),data)]
        if idxs: print("  ",pat,len(idxs),idxs[:8])
