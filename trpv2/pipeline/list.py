import json,urllib.request,urllib.parse,time,sys
B="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
def get(u,tries=5):
  for k in range(tries):
    try:
      time.sleep(0.4);return urllib.request.urlopen(u,timeout=60).read().decode()
    except Exception as e:
      time.sleep(2+3*k)
  raise SystemExit("fail "+u)
out={}
for g in ["TRPV1","TRPV2","TRPV3","TRPV4","TRPV5","TRPV6"]:
  term=f'{g}[gene] AND refseq[filter] AND vertebrata[orgn]'
  r=json.loads(get(B+"esearch.fcgi?db=protein&retmode=json&usehistory=y&retmax=0&term="+urllib.parse.quote(term)))["esearchresult"]
  n=int(r["count"]);we,qk=r["webenv"],r["querykey"];rows=[]
  for s in range(0,n,500):
    d=json.loads(get(B+f"esummary.fcgi?db=protein&retmode=json&query_key={qk}&WebEnv={we}&retstart={s}&retmax=500"))["result"]
    for u in d["uids"]:
      x=d[u];rows.append([x["caption"],x["slen"],x["organism"],x["taxid"],x["title"]])
  out[g]=rows;print(g,n,len(rows),file=sys.stderr)
json.dump(out,open("summ.json","w"))
