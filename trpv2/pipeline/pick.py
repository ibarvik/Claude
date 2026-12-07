import json,re,sys,collections
d=json.load(open("summ.json"));pick={}
for g,rows in d.items():
  by=collections.defaultdict(list)
  for acc,ln,org,tax,title in rows:
    if "LOW QUALITY" in title or "partial" in title.lower() or not (500<=ln<=1100): continue
    if not re.search(r"subfamily V member %s\b"%g[-1],title): continue
    by[tax].append((acc,ln,org,title))
  for tax,L in by.items():
    L.sort(key=lambda x:(not x[0].startswith("NP_"),"isoform X1" not in x[3] and "isoform" in x[3],-x[1]))
    a=L[0];pick[a[0]]=(g,a[2],tax)
  print(g,len(by),file=sys.stderr)
json.dump(pick,open("pick.json","w"));print(len(pick))
