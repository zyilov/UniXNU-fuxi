d=open(r"D:\ai\deepseek\adbtmp\fuxi8550","rb").read(64)
print(d[:4].hex(), "class", d[4], "machine", int.from_bytes(d[18:20],'little'), "type", int.from_bytes(d[16:18],'little'))
print(d.hex())
