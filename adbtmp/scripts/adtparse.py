import struct,sys
d=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img","rb").read()
# Find the ADT tree: search for a root node pattern; root has 0 properties maybe and children count. Let's find via property "dram-base" at 0x1db3bcc. Walk backwards: property record is 32-byte name + 4 len + value. before "dram-base" name start at 0x1db3bcc-0? Actually name field begins at 0x1db3bcc. Its record begins at 0x1db3bcc. Before it should be value of previous prop, then previous record. Let's find a plausible root by scanning candidates.
def parse_node(data, off, depth=0, maxdepth=5):
    props, children = struct.unpack_from("<II", data, off)
    off += 8
    if props > 400 or children > 400:
        return None
    out=[]
    for _ in range(props):
        name = data[off:off+32].split(b"\0")[0].decode("latin1")
        ln = struct.unpack_from("<I", data, off+32)[0]
        off += 36
        if off+ln > len(data): return None
        val = data[off:off+ln]
        off += (ln+3)&~3
        out.append((name, ln, val))
    kids=[]
    for _ in range(children):
        r = parse_node(data, off, depth+1, maxdepth)
        if r is None: return None
        node, off = r
        kids.append(node)
    return ({"props":out, "children":kids}, off)

# try offsets before 0x1db3bcc at 36-byte alignment guesses
for cand in range(0x1db3b00, 0x1db3bd0):
    r = parse_node(d, cand)
    if r is None: continue
    node, end = r
    # validate that end near 0x1db5xxx and node has children
    if 0x1db5c00 <= end <= 0x1db6400:
        print("root candidate", hex(cand), "end", hex(end), "children", len(node["children"]))
        break
