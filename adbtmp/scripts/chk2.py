import os
p = r"D:\ai\deepseek\xiaomi13??\ios-build\libfuxi8550.so"
d = open(p,"rb").read(64)
print(d[:16].hex(), d[:4], len(open(p,"rb").read()))
print(open(r"D:\ai\deepseek\xiaomi13??\ios-build\run_failed.log").read()[:1500])
