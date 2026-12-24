import mmap
paths = [r'D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img',
         r'D:\ai\deepseek\adbtmp\toywl\images\ios-27.0.1-24A446-v57ap\fuxi\payload\payload.img',
         r'D:\ai\deepseek\adbtmp\art\ios-27.0.1-24A446-v57ap\fuxi\boot\boot.img',
         r'D:\ai\deepseek\adbtmp\art\ios-27.0.1-24A446-v57ap\fuxi\payload\payload.img']
pats = [b'DARWINBOOT', b'hand-off to the kernel', b'Synchronous Exception', b'DarwinEnter', b'Exiting boot services', b'DarwinBoot']
for p in paths:
    try:
        f = open(p, 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    except Exception as e:
        print(p, 'ERR', e); continue
    print('==', p, m.size())
    for pat in pats:
        hits = []; s = 0
        while True:
            i = m.find(pat, s)
            if i < 0: break
            hits.append(hex(i)); s = i + 1
            if len(hits) >= 6: break
        print(' ', pat, len(hits), hits)
    m.close(); f.close()
