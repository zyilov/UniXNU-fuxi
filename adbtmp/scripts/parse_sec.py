import struct, lzma

p = r'D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img'
data = open(p, 'rb').read()

def u16(o): return struct.unpack('<H', data[o:o+2])[0]
def u24(o): return data[o] | (data[o+1]<<8) | (data[o+2]<<16)
def u32(o): return struct.unpack('<I', data[o:o+4])[0]
def u64(o): return struct.unpack('<Q', data[o:o+8])[0]

def sections(start, end, depth=0):
    off = start
    out = []
    while off + 4 <= end:
        off = (off + 3) & ~3
        if off + 4 > end: break
        size = u24(off)
        typ = data[off+3]
        hdr = 4
        if size == 0xFFFFFF:
            size = u32(off+4)
            hdr = 8
        if size == 0:
            break
        print('  '*depth, 'SEC', hex(off), 'type', hex(typ), 'size', hex(size))
        out.append((off, typ, size, hdr))
        if typ == 0x0B or typ == 0x0C or typ == 0x10:  # FV_IMAGE
            sections(off+hdr, off+size, depth+1)
        elif typ == 0x02:  # GUID_DEFINED
            g = data[off+hdr:off+hdr+16]
            doff = u16(off+hdr+16); attr = u16(off+hdr+18)
            print('  '*depth, '  GUIDDEF guid', g.hex(), 'dataoff', doff, 'attr', hex(attr))
            # LZMA GUID: EE4E5898-3914-4259-9D6E-DC7BD79403CF = 98584eee143959429d6edc7bd79403cf
            if g == bytes.fromhex('98584eee143959429d6edc7bd79403cf'):
                raw = data[off+hdr+doff:off+size]
                try:
                    dec = lzma.decompress(raw)
                    print('  '*depth, '  LZMA decompressed', len(dec), 'bytes')
                    open(r'D:\ai\deepseek\adbtmp\toywl_dxe.bin','wb').write(dec)
                except Exception as e:
                    print('  '*depth, '  lzma fail', e)
        off += size
    return out

sections(0x12000+24, 0x12000+0x93025, 1)
