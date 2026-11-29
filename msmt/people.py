import json,os,re,unicodedata,collections
d=json.load(open('data.json'))
P={p[0]:p for p in d['projects']}
G={k:v['g'] for k,v in d['progs'].items()}
def grp(prog):
  g=G.get(prog,'EU'); return 'OTH' if g in('MOB','OLD') else g
TITLE=re.compile(r"\b(prof|doc|dr|mgr|ing|rndr|mudr|phdr|judr|paeddr|pharmdr|mvdr|thdr|thlic|rsdr|bc|ba|ma|msc|bsc|mba|ph\.?d|csc|drsc|dsc|dis|arch|akad|mga|mgba|llm|dr\.h\.c|et|mph|meng|dipl|habil|art|ll\.m|m\.a|b\.a|m\.sc)\b\.?",re.I)
def strip_titles(n):
  n=re.sub(r'\(.*','',n)
  n=re.sub(r',',' ',n)
  w=[x for x in n.split() if not TITLE.fullmatch(x.strip('.').lower()+'' ) and not re.fullmatch(r"(?i)(prof|doc|dr|mgr|ing|rndr|mudr|phdr|judr|paeddr|pharmdr|mvdr|thdr|bc|mga|mba|ph\.?d\.?|csc\.?|drsc\.?|dsc\.?|dis\.?|dr\.h\.c\.?|ll\.?m\.?|m\.?sc\.?|b\.?sc\.?|m\.?a\.?|b\.?a\.?|ing\.arch\.?|akad\.?|arch\.?|et|habil\.?|dipl\.?-ing\.?|mph|msc|bsc)\.?",x)]
  return ' '.join(w)
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def clean_inst(n):
  n=re.sub(r',?\s*v\.\s?v\.\s?i\.?','',n).strip().rstrip(',')
  return n.replace('Ústav fyzikální chemie J. Heyrovského AV ČR','Heyrovského ústav AV ČR')
people={}; byname=collections.defaultdict(set)
miss=0; nopi=0; roles=collections.Counter()
for code,p in P.items():
  fn='sf/'+code.replace('/','_')+'.json'
  if not os.path.exists(fn): miss+=1; continue
  j=json.load(open(fn))
  parts=(j.get('project-participants') or {}).get('data') or []
  if not parts: nopi+=1; continue
  seen=set()
  for pa in parts:
    role='l' if pa.get('role')=='Příjemce' else 'c'; roles[pa.get('role')]+=1
    for s in pa.get('solvers') or []:
      full=s.get('fullname','')
      m=re.search(r'vedidk=(\d+)',full)
      disp=re.sub(r'\s*\(.*','',full).strip()
      bare=strip_titles(disp)
      if not bare: continue
      key='v'+m.group(1) if m else 'n'+norm(bare)+'|'+norm(pa['name'].split(' / ')[0])
      if (key,code) in seen: continue
      seen.add((key,code))
      pr=people.setdefault(key,{'name':disp,'bare':bare,'inst':clean_inst(pa['name']),'y':0,'p':[]})
      if p[3]>=pr['y']: pr['name']=disp; pr['inst']=clean_inst(pa['name']); pr['y']=p[3]
      pr['p'].append([p[3],grp(p[1]),code,p[5][:110],role,p[2] or p[1]])
      byname[norm(bare)].add(key)
# merge name-only records into a vedidk record of same name and same institution
merged=0
for nm,keys in byname.items():
  vk=[k for k in keys if k[0]=='v']; nk=[k for k in keys if k[0]=='n']
  for k in nk:
    inst=k.split('|')[1]
    tgt=[v for v in vk if any(norm(x) for x in [people[v]['inst']] if norm(people[v]['inst'].split(' / ')[0])==inst)]
    if len(vk)==1 and not tgt: tgt=vk if norm(people[vk[0]]['inst'].split(' / ')[0])==inst else []
    if len(tgt)==1:
      people[tgt[0]]['p']+=people[k]['p']; del people[k]; merged+=1
out=[]
for k,v in people.items():
  ps=sorted({x[2]:x for x in v['p']}.values(),key=lambda x:(x[0],x[2]))
  out.append({'name':v['name'],'inst':v['inst'],'p':ps})
out.sort(key=lambda x:-len(x['p']))
json.dump(out,open('people.json','w'),ensure_ascii=False,separators=(',',':'))
nl=sum(1 for x in out if any(q[4]=='l' for q in x['p'])); nc=sum(1 for x in out if any(q[4]=='c' for q in x['p']))
print('missing',miss,'noparts',nopi,'people',len(out),'lead',nl,'co',nc,'merged',merged,roles)
print('vedidk share',sum(1 for k in people if k[0]=='v')/len(people))
c=collections.Counter(len(x['p']) for x in out);print(sorted(c.items()))
for x in out[:25]: print(len(x['p']),x['name'],'|',x['inst'],'|',collections.Counter(q[1] for q in x['p']),sum(q[4]=='l' for q in x['p']))
