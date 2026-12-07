import json,sys,collections,pickle
pick=json.load(open("pick.json"))
def rd(f):
  s={};k=None;h={}
  for l in open(f):
    l=l.rstrip()
    if l.startswith(">"): k=l[1:].split()[0];s[k]=[];h[k]=l
    else: s[k].append(l)
  return {k:"".join(v).upper() for k,v in s.items()},h
S,H=rd(sys.argv[1]);ref=S["NP_057197.2"]
foc=[i for i,c in enumerate(ref) if c!="-"];print("focus",len(foc))
seqs={k:"".join(v[i] for i in foc) for k,v in S.items()}
keep={k:v for k,v in seqs.items() if v.count("-")/len(v)<=0.3}
print("after gap filter",len(keep))
cnt=collections.defaultdict(collections.Counter)
for k,v in keep.items(): cnt[pick[k.split(".")[0]][0]][v[368]+v[654]]+=1
for g in sorted(cnt): print(g,sum(cnt[g].values()),cnt[g].most_common(6))
pickle.dump((keep,H),open(sys.argv[2],"wb"))
