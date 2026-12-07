import json,urllib.request,urllib.parse,time
B="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
p=json.load(open("pick.json"));accs=list(p);out=open("all.fasta","w")
for i in range(0,len(accs),200):
  data=urllib.parse.urlencode({"db":"protein","rettype":"fasta","retmode":"text","id":",".join(accs[i:i+200])}).encode()
  for k in range(5):
    try: txt=urllib.request.urlopen(B,data=data,timeout=120).read().decode();break
    except Exception as e: time.sleep(3+3*k)
  out.write(txt);time.sleep(0.5)
out.close()
