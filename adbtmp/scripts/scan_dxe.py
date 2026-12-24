import struct, re

dec = open(r'D:\ai\deepseek\adbtmp\toywl_dxe.bin', 'rb').read()
fv = dec.find(b'_FVH') - 0x28
print('fv', hex(fv))

def u16(o): return struct.unpack('<H', dec[o:o+2])[0]
def u24(o): return dec[o] | (dec[o+1]<<8) | (dec[o+2]<<16)
def u32(o): return struct.unpack('<I', dec[o:o+4])[0]
def u64(o): return struct.unpack('<Q', dec[o:o+8])[0]

flen = u64(fv+0x20)
hlen = u16(fv+0x30)
ext = u16(fv+0x34)
print('FV len', hex(flen), 'hlen', hex(hlen), 'ext', hex(ext))
bm = fv + 0x38
while True:
    nb = u32(bm); bl = u32(bm+4)
    print('blockmap', hex(nb), hex(bl))
    bm += 8
    if nb == 0 and bl == 0: break
off = bm + ext
end = len(dec)
names = {1:'RAW',2:'FREEFORM',3:'SECURITY_CORE',4:'PEI_CORE',5:'DXE_CORE',6:'PEIM',7:'DRIVER',8:'COMBINED_PEIM_DRIVER',9:'APPLICATION',10:'SMM',11:'FV_IMAGE',12:'COMBINED_SMM_DXE',13:'SMM_CORE',15:'MM',18:'FREEFORM_EX'}
files = []
while off + 24 <= end:
    off = (off + 7) & ~7
    if off + 24 > end: break
    g = dec[off:off+16]
    if g == b'\xff'*16:
        print('free at', hex(off)); break
    typ = dec[off+18]; attr = dec[off+19]
    size = dec[off+20] | (dec[off+21]<<8) | (dec[off+22]<<16)
    hdr = 24
    if size == 0xFFFFFF:
        size = u64(off+24) & 0xFFFFFFFFFFFFFF; hdr = 32
    if size == 0: break
    files.append((off, typ, size, g, hdr))
    off += size
print('files', len(files))
for (o,t,s,g,h) in files:
    ui = ''
    p = o + h
    while p + 4 <= o + s:
        p = (p + 3) & ~3
        if p+4 > o+s: break
        sz = u24(p); st = dec[p+3]; sh = 4
        if sz == 0xFFFFFF:
            sz = u32(p+4); sh = 8
        if sz == 0: break
        if st == 0x10 and sz > 4:
            ui = dec[p+sh:p+sz].decode('utf-16-le', 'ignore').strip('\x00')
            break
        p += sz
    print(hex(o), names.get(t,t), hex(s), g.hex()[:8], '|', ui)
