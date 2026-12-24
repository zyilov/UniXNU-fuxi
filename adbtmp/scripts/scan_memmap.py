import struct, sys
base = r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi"
files = {
 "boot": base + r"\boot\boot.img",
 "payload": base + r"\payload\payload.img",
 "dxe": r"D:\ai\deepseek\adbtmp\toywl_dxe.bin",
 "dboot": r"D:\ai\deepseek\adbtmp\toywl_darwinboot_drv.bin",
}
needles = {
 "str_DRAMbank": b"DRAM bank",
 "str_Xiaomi13": b"Xiaomi 13",
 "v_8C0000000": struct.pack("<Q", 0x8C0000000),
 "v_200200000": struct.pack("<Q", 0x200200000),
 "v_200000000": struct.pack("<Q", 0x200000000),
 "v_8C0004000": struct.pack("<Q", 0x8C0004000),
 "v_AC0004000": struct.pack("<Q", 0xAC0004000),
 "str_darwinboot_mem": b"darwinboot-memory",
}
for fn, p in files.items():
    try:
        data = open(p, "rb").read()
    except Exception as e:
        print(fn, "ERR", e); continue
    print(f"== {fn} len={len(data):#x}")
    for name, n in needles.items():
        pos = 0; hits = []
        while True:
            i = data.find(n, pos)
            if i < 0: break
            hits.append(hex(i)); pos = i + 1
            if len(hits) > 20: break
        if hits: print(f"  {name}: {hits}")
