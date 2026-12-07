import pickle,numpy as np,time,json
keep,H=pickle.load(open(__import__("sys").argv[1],"rb"))
ids=list(keep);AL="-ACDEFGHIKLMNPQRSTVWY";m={c:i for i,c in enumerate(AL)}
X=np.array([[m.get(c,0) for c in keep[k]] for k in ids],dtype=np.int8);N,L=X.shape;q=21
oh=np.zeros((N,L*q),dtype=np.float32);oh[np.arange(N)[:,None],np.arange(L)*q+X]=1
t=time.time();S=oh@oh.T;w=1.0/((S>=0.8*L).sum(1));Neff=w.sum();print("N",N,"L",L,"Neff",round(Neff,1),time.time()-t)
lam=0.5;W=w/Neff
fi=(W[:,None]*oh).sum(0).reshape(L,q)
fij=(oh*W[:,None]).T@oh  # (Lq,Lq)
fi=(1-lam)*fi+lam/q
fij=(1-lam)*fij+lam/q/q
for i in range(L):
  fij[i*q:(i+1)*q,i*q:(i+1)*q]=np.diag(fi[i])
fl=fi.reshape(-1);C=fij-np.outer(fl,fl)
idx=np.array([i*q+a for i in range(L) for a in range(1,q)])
C=C[np.ix_(idx,idx)].astype(np.float64);del fij
t=time.time();E=-np.linalg.inv(C);print("inv",time.time()-t);qq=q-1
FN=np.zeros((L,L))
for i in range(L):
  Ei=E[i*qq:(i+1)*qq]
  for j in range(i+1,L):
    e=np.zeros((q,q));e[1:,1:]=Ei[:,j*qq:(j+1)*qq]
    e=e-e.mean(0)[None,:]-e.mean(1)[:,None]+e.mean()
    FN[i,j]=FN[j,i]=np.sqrt((e[1:,1:]**2).sum())
mean=FN.sum(1)/(L-1);tot=FN.sum()/(L*(L-1))
APC=FN-np.outer(mean,mean)/tot;np.fill_diagonal(APC,0)
np.save(__import__("sys").argv[2],APC.astype(np.float32));np.save(__import__("sys").argv[2]+".w.npy",w.astype(np.float32))
json.dump({"N":int(N),"L":int(L),"Neff":float(Neff)},open(__import__("sys").argv[2]+".json","w"))
iu=np.triu_indices(L,1);v=APC[iu];sep=iu[1]-iu[0]
a,b=368,654;s=APC[a,b];print("pair score",s,"rank among all",int((v>s).sum())+1,"of",len(v),"rank |i-j|>5",int(((v>s)&(sep>5)).sum())+1)
