import gemmi,pickle,numpy as np,json
from Bio import Align
from Bio.Align import substitution_matrices as sm
keep,H=pickle.load(open("keep_fast.pkl","rb"));hum=keep["NP_057197.2"]
st=gemmi.read_structure("../pdb/7YEP.cif.gz");m=st[0]
chs=[[r for r in c if gemmi.find_tabulated_residue(r.name) and gemmi.find_tabulated_residue(r.name).is_amino_acid()] for c in m];chs=[c for c in chs if len(c)>400]
seqc="".join(gemmi.find_tabulated_residue(r.name).one_letter_code.upper() for r in chs[0]).replace("X","A")
print("chains",len(chs),len(seqc))
al=Align.PairwiseAligner();al.substitution_matrix=sm.load("BLOSUM62");al.open_gap_score=-11;al.extend_gap_score=-1;al.mode="global"
a=al.align(hum,seqc)[0]
mp={}  # human index -> structure residue index
for (s1,e1),(s2,e2) in zip(*a.aligned):
  for k in range(e1-s1): mp[s1+k]=s2+k
print("mapped",len(mp),"of",len(hum))
def cb(r):
  at=r.find_atom("CB","*") or r.find_atom("CA","*");return np.array(at.pos.tolist()) if at else None
P=[[cb(r) for r in c] for c in chs]
L=len(hum);D=np.full((L,L),np.inf)
hi=sorted(mp)
for c1 in range(len(chs)):
  for c2 in range(len(chs)):
    A=np.array([P[c1][mp[i]] if P[c1][mp[i]] is not None else [np.nan]*3 for i in hi]);B=np.array([P[c2][mp[i]] if P[c2][mp[i]] is not None else [np.nan]*3 for i in hi])
    d=np.sqrt(((A[:,None,:]-B[None,:,:])**2).sum(-1));d=np.where(np.isnan(d),np.inf,d)
    sub=D[np.ix_(hi,hi)];D[np.ix_(hi,hi)]=np.minimum(sub,d)
np.save("cb_7YEP.npy",D.astype(np.float32))
print("human 369-655 CB min",D[368,654])
