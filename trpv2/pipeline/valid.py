import numpy as np,sys
A=np.load(sys.argv[1]);D=np.load("cb_7YEP.npy");L=A.shape[0]
iu=np.triu_indices(L,1);sep=iu[1]-iu[0];ok=(sep>=6)&np.isfinite(D[iu])
v=A[iu][ok];d=D[iu][ok];o=np.argsort(-v)
for k in [50,100,L//4,L//2,L]:
  print(f"top {k}: precision {np.mean(d[o[:k]]<8):.2f}")
print("random baseline",np.mean(d<8).round(3))
s=A[368,654];print("pair rank (|i-j|>=6, structured):",int((v>s).sum())+1,"of",len(v))
