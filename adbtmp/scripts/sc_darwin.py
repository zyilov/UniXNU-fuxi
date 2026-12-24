import sys
s=open(r'D:\ai\deepseek\adbtmp\DarwinBoot.c',encoding='utf-8',errors='replace').read().splitlines()
for i,l in enumerate(s):
    if 'DarwinEnter' in l or '0x40000000' in l or '0x80000000' in l:
        print(i+1, l)
