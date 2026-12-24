p1="D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\boot\\boot.img"
p2="D:\\ai\\deepseek\\adbtmp\\toywl\\images\\ios-27.0.1-24A446-v57ap\\fuxi\\payload\\payload.img"
d1=open(p1,"rb").read(); d2=open(p2,"rb").read()
o1=31153428; o2=27999508
print("boot around:", repr(d1[o1-80:o1+160]))
print()
print("payload around:", repr(d2[o2-80:o2+160]))
print()
print("boot dram-base:", repr(d1[31144908-60:31144908+120]))
print("payload dram-base:", repr(d2[27990988-60:27990988+120]))
