import struct
d=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img","rb").read()
# find ADT header? Look at region 0x1db3b00..0x1db6000 as ASCII tree text dump of property names
# We'll scan for property names and print all occurrences of interest
for key in [b"dram-base", b"dram-size", b"darwinboot-memory-size", b"darwinboot-memory-floor", b"darwinboot-memory-excluded", b"owned-memory", b"memory-size", b"apple,memory"]:
    i=0
    while True:
        i=d.find(key,i)
        if i<0: break
        print(key.decode(), hex(i))
        i+=1
