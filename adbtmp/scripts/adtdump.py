d=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img","rb").read()
pl=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\payload\payload.img","rb").read()
for name,buf in [("boot",d),("payload",pl)]:
    i=buf.find(b"darwinboot-memory-size")
    print(name, "at", hex(i) if i>=0 else i)
    if i>=0:
        print(buf[i-96:i+128].hex())
        print(repr(buf[i-96:i+128]))
