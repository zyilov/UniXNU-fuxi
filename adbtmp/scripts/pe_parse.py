import struct, re
from capstone import *

dec = open(r'D:\ai\deepseek\adbtmp\toywl_dxe.bin', 'rb').read()
# find all 'MZ' PE images (e_lfanew -> PE\0\0)
imgs = []
i = 0
while True:
    i = dec.find(b'MZ', i)
    if i < 0: break
    if i + 0x40 < len(dec):
        e = struct.unpack('<I', dec[i+0x3c:i+0x40])[0]
        if 0 < e < 0x400 and dec[i+e:i+e+4] == b'PE\0\0':
            imgs.append(i)
    i += 2
print('PE images', len(imgs))
# find which image contains DarwinBoot.pdb
target = b'DarwinBoot.pdb'
tp = dec.find(target)
print('DarwinBoot.pdb at', hex(tp))
for k, a in enumerate(imgs):
    nxt = imgs[k+1] if k+1 < len(imgs) else len(dec)
    if a <= tp < nxt:
        print('DarwinBoot image at', hex(a), 'to', hex(nxt), 'size', hex(nxt-a))
        img = a
        break
# parse PE sections and find "Darwin" exported / debug
a = img
pe = a + struct.unpack('<I', dec[a+0x3c:a+0x40])[0]
machine = struct.unpack('<H', dec[pe+4:pe+6])[0]
nsec = struct.unpack('<H', dec[pe+6:pe+8])[0]
optsz = struct.unpack('<H', dec[pe+20:pe+22])[0]
print('machine', hex(machine), 'nsec', nsec, 'optsz', hex(optsz), 'pe', hex(pe))
opt = pe + 24
imgbase = struct.unpack('<Q', dec[opt+24:opt+32])[0] if machine == 0xAA64 else struct.unpack('<I', dec[opt+28:opt+32])[0]
ep = struct.unpack('<I', dec[opt+16:opt+20])[0]
print('imgbase', hex(imgbase), 'entry', hex(ep))
secs = []
so = opt + optsz
for s in range(nsec):
    o = so + 40*s
    name = dec[o:o+8].rstrip(b'\0').decode('latin1')
    vsz, va, rsz, rptr = struct.unpack('<IIII', dec[o+8:o+24])
    secs.append((name, va, vsz, rptr, rsz))
    print('sec', name, hex(va), hex(vsz), hex(rptr), hex(rsz))
# dump Debug directory to find pdb and its offset; find codeview RSDS
rsds = dec.find(b'RSDS', a, a+ (len(dec)-a))
# find string DarwinBoot.pdb position inside image, and map to rva? Just dump image code.
# Determine file offset for RVA: entry point in VA space; also find '.pdb' references.
# Just dump full image to file
end = max(rptr+rsz for _,_,_,rptr,rsz in secs)
raw = dec[a:a+end]
open(r'D:\ai\deepseek\adbtmp\toywl_darwinboot_drv.bin','wb').write(raw)
print('dumped', len(raw))
# Search for the debug string "DARWINBOOT" in image? none (DEBUG strings maybe stripped by format).
# Search for "NO WINDOW %lx" UTF-16
for s in ['NO WINDOW', 'DARWINBOOT', 'armcpu', 'Synchronous']:
    print(s, raw.find(s.encode('utf-16-le')), raw.find(s.encode()))
