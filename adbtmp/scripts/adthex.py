d=open(r"D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img","rb").read()
print("boot.img around ADT start 0x1db3b00:")
print(d[0x1db3b00:0x1db3d00].hex())
