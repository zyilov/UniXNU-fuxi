d=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img","rb").read()
# dump around darwinboot-memory-size at 0x1db5d14
s=0x1db5d14
print("s",hex(s))
print(d[s-64:s+160].hex())
# parse: name at 0x1db5d14, 32-byte field then 4-byte length
# Let's print bytes with offsets relative to s
for i in range(-16, 120, 16):
    print(hex(s+i), d[s+i:s+i+16].hex(), repr(d[s+i:s+i+16]))
print("---- around 0x8C0004000 at 0x1db3bf0")
t=0x1db3bf0
print(d[t-128:t+128].hex())
for i in range(-128, 128, 16):
    print(hex(t+i), d[t+i:t+i+16].hex(), repr(d[t+i:t+i+16]))
