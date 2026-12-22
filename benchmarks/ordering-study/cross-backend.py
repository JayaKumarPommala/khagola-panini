import ctypes as c,random,struct,sys
lib=c.CDLL('/tmp/order-original.so')
I=c.c_int64
lib.kh_eval.argtypes=[c.POINTER(I),c.POINTER(I)]
rng=random.Random(45891)
with open('/tmp/kh-cross.bin','wb') as f:
 for j in range(10000):
  v=[0]*32
  v[0]=([0,1,299999,300000,300001,3599999,3600000][j%7] if j<700 else rng.randrange(3600001))
  v[1]=10000;v[2]=rng.randrange(10000);v[3]=100
  v[4]=j%6;v[5]=0;v[9]=1 if j%3 else 4;v[10]=j%13
  for k in range(11,27,2):v[k]=rng.randrange(3600000);v[k+1]=10000
  v[27]=j%2
  if j%101==0:v[1]=0
  inp=(I*32)(*v);out=(I*128)()
  status=lib.kh_eval(inp,out)
  f.write(struct.pack('<161q',*v,status,*out))
