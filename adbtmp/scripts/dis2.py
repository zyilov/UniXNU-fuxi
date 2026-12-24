import capstone
p = r"D:\ai\deepseek\adbtmp\toywl_darwinboot_drv.bin"
data = open(p,"rb").read()
# PE: .text rva 0x1000 raw 0x400 size 0x9a00
off0 = 0x400 - 0x1000
md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
def dis(rva_start, rva_end, base=0):
    s = rva_start + off0; e = rva_end + off0
    for i in md.disasm(data[s:e], rva_start):
        print(f"{base+i.address:08x} ({i.address:04x}): {i.mnemonic:10} {i.op_str}")
print("=== around 0x10a0-0x1130 ===")
dis(0x10a0, 0x1134, 0xC6872000)
print("=== around 0x4e60-0x4ea0 ===")
dis(0x4e60, 0x4ea0, 0xC6872000)
