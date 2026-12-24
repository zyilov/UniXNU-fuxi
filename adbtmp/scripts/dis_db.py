from capstone import *

raw = open(r'D:\ai\deepseek\adbtmp\toywl_darwinboot_drv.bin', 'rb').read()
text = raw[0x400:0x400+0x9a00]
md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
md.detail = True

def disasm(start_rva, end_rva, base_rva=None):
    off0 = start_rva - 0x1000
    off1 = end_rva - 0x1000
    print(f'=== {hex(start_rva)}..{hex(end_rva)} ===')
    for ins in md.disasm(text[off0:off1], start_rva):
        print(f'{ins.address:#06x}: {ins.mnemonic} {ins.op_str}')

disasm(0x1048, 0x11c0)
