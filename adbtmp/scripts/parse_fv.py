import struct

p = r'D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img'
data = open(p, 'rb').read()

def u16(o): return struct.unpack('<H', data[o:o+2])[0]
def u32(o): return struct.unpack('<I', data[o:o+4])[0]
def u64(o): return struct.unpack('<Q', data[o:o+8])[0]

fv = 0x2000
sig = fv + 0x28
flen = u64(fv + 0x20)
attrs = u32(sig + 4)
hlen = u16(sig + 8)
cks = u16(sig + 10)
ext = u16(sig + 12)
rev = data[sig + 15]
print('FV len', hex(flen), 'attrs', hex(attrs), 'hlen', hex(hlen), 'ext', hex(ext), 'rev', rev)
bm = fv + 0x38
while True:
    nb = u32(bm); bl = u32(bm+4)
    print('blockmap', hex(nb), hex(bl))
    bm += 8
    if nb == 0 and bl == 0: break
off = bm
end = fv + flen
print('FFS start', hex(off), 'end', hex(end))

def parse_ffs(start, end, base, depth=0):
    off = start
    files = []
    while off + 24 <= end:
        off = (off + 7) & ~7
        if off + 24 > end: break
        g = data[off:off+16]
        if g == b'\xff'*16:
            print('  '*depth, 'free at', hex(off)); break
        typ = data[off+18]; attr = data[off+19]
        size = data[off+20] | (data[off+21]<<8) | (data[off+22]<<16)
        state = data[off+23]
        hdr = 24
        if size == 0xFFFFFF:
            size = u64(off+24) & 0xFFFFFFFFFFFFFF
            hdr = 32
        if size == 0: break
        files.append((off, typ, attr, size, hdr, g))
        print('  '*depth, hex(off), 'type', hex(typ), 'attr', hex(attr), 'size', hex(size), 'state', hex(state), g.hex()[:8])
        off += size
    return files

files = parse_ffs(off, end, fv)
names = {1:'RAW',2:'FREEFORM',3:'SECURITY_CORE',4:'PEI_CORE',5:'DXE_CORE',6:'PEIM',7:'DRIVER',8:'COMBINED_PEIM_DRIVER',9:'APPLICATION',10:'SMM',11:'FV_IMAGE',12:'COMBINED_SMM_DXE',13:'SMM_CORE',15:'MM',18:'FREEFORM_EX'}
print('files', len(files))
for (o,t,a,s,h,g) in files:
    print(hex(o), names.get(t,t), hex(s))
