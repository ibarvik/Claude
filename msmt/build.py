import csv,collections,re,json,datetime as dt
csv.field_size_limit(10**9)
D='dl/'
PROG={r['kod_programu']:r for r in csv.DictReader(open(D+'CEA-programy.csv',encoding='utf-8'))}
GROUP={}
for k in ['LM','MS']: GROUP[k]='INFRA'
for k in ['EF','EH','EE','ED']: GROUP[k]='OP'
for k in ['LT','LU']: GROUP[k]='IE'
for k in ['LL','LX','LV','LK']: GROUP[k]='EXC'
for k in ['LO','LQ']: GROUP[k]='NPU'
for k in ['8J','8H','9G','8X']: GROUP[k]='MOB'
for k in ['LD','LE','LF','LG','LH','LJ','LR']: GROUP[k]='OLD'
def grp(p): return GROUP.get(p,'EU')
SUBN={'LTAUSA':'INTER-ACTION · USA','LUAUS':'INTER-ACTION · USA','LTAIN':'INTER-ACTION · India','LTACH':'INTER-ACTION · China','LTAB':'INTER-ACTION · Bavaria','LUABA':'INTER-ACTION · Bavaria','LTARF':'INTER-ACTION · Russia','LTAIZ':'INTER-ACTION · Israel','LUAIZ':'INTER-ACTION · Israel','LUAKR':'INTER-ACTION · Korea','LUASK':'INTER-ACTION · LUASK call','LTC':'INTER-COST','LUC':'INTER-COST','LTE':'INTER-EUREKA','LUE':'INTER-EUREKA','LUEBR':'INTER-EUREKA','LTI':'INTER-INFORM','LTT':'INTER-TRANSFER','LTV':'INTER-VECTOR'}
def sub(code,prog):
  if prog not in('LT','LU'): return ''
  m=re.match(r'^[A-Z]+',code).group(0)
  return SUBN.get(m,m)
def otype(pf,kat,name):
  if pf=='VVS' or kat=='VS': return 'UNI'
  if kat=='AV' or 'AV ČR' in name or 'Akademie věd' in name and pf=='VVI': return 'CAS'
  return 'OTHER'
def clean(n):
  n=re.sub(r',?\s*v\.\s?v\.\s?i\.?','',n).strip().rstrip(',')
  n=re.sub(r'^CESNET.*','CESNET',n)
  n=n.replace('Ústav fyzikální chemie J. Heyrovského AV ČR','Heyrovského ústav AV ČR')
  return n
REG={'CZ010':'Praha','CZ020':'Středočeský','CZ031':'Jihočeský','CZ032':'Plzeňský','CZ041':'Karlovarský','CZ042':'Ústecký','CZ051':'Liberecký','CZ052':'Královéhradecký','CZ053':'Pardubický','CZ063':'Vysočina','CZ064':'Jihomoravský','CZ071':'Olomoucký','CZ072':'Zlínský','CZ080':'Moravskoslezský'}
allP=[r for r in csv.DictReader(open(D+'CEP-projekty.csv',encoding='utf-8')) if r['poskytovatel']=='MSM']
UC=collections.defaultdict(list)
for r in csv.DictReader(open(D+'CEP-ucastnici.csv',encoding='utf-8')):
  if r['poskytovatel']=='MSM': UC[r['kod_projektu']].append(r)
units={};ulist=[]
def uid(pf,kat,name,oj,kraj):
  name=clean(name); t=otype(pf,kat,name)
  u=(oj.strip() or '(celá instituce)') if t=='UNI' else '(celá instituce)'
  k=(t,name,u)
  if k not in units: units[k]=len(ulist); ulist.append([t,name,u,REG.get(kraj,'')])
  return units[k]
def f(x):
  try: return float(x)
  except: return 0.0
def pdate(s,y,end=False):
  if s: return dt.date.fromisoformat(s)
  return dt.date(int(y),12,31) if end else dt.date(int(y),1,1)
# annual spend for all running projects
annual=collections.defaultdict(lambda: collections.defaultdict(float))
for r in allP:
  if not r['rok_ukonceni'] or int(r['rok_ukonceni'])<2012: continue
  s=pdate(r['datum_zahajeni'],r['rok_zahajeni']); e=pdate(r['datum_ukonceni'],r['rok_ukonceni'],True)
  tot=(e-s).days+1; sup=f(r['statni_podpora_na_dobu_reseni'])+f(r['podpora_z_verejnych_zahranicnich_zdroju'])
  if tot<=0: continue
  for y in range(s.year,e.year+1):
    a=max(s,dt.date(y,1,1)); b=min(e,dt.date(y,12,31))
    annual[grp(r['kod_programu'])][y]+=sup*((b-a).days+1)/tot
ANN={g:{y:round(v/1e6,1) for y,v in sorted(d.items()) if 2012<=y<=2031} for g,d in annual.items()}
projs=[]
for r in allP:
  if not('2016'<=r['rok_zahajeni']<='2026'): continue
  lead=uid(r['pravni_forma'],r['kategorie'],r['nazev_organizace'],r['organizacni_jednotka'],r['kraj_sidla'])
  parts=[]
  for u in UC[r['kod_projektu']]:
    i=uid(u['pravni_forma'],u['kategorie'],u['nazev_ucastnika'],u['organizacni_jednotka'],u['kraj_sidla'])
    if i!=lead and i not in parts: parts.append(i)
  oecd=(r['hlavni_vedni_obor_oecd'] or '')[:1]
  title=(r['nazev_projektu_anglicky'] or r['nazev_projektu_originalni']).strip()
  projs.append([r['kod_projektu'],r['kod_programu'],sub(r['kod_projektu'],r['kod_programu']),int(r['rok_zahajeni']),int(r['rok_ukonceni'] or 0),title[:140],lead,round((f(r['statni_podpora_na_dobu_reseni'])+f(r['podpora_z_verejnych_zahranicnich_zdroju']))/1e3),round(f(r['celkove_naklady_na_dobu_reseni'])/1e3),oecd,int(r['pocet_vyskytu_vysledku_riv'] or 0),parts,r['nazev_projektu_originalni'].strip()[:140]])
V=[v for v in csv.DictReader(open(D+'VES.csv',encoding='utf-8')) if v['poskytovatel']=='MSM' and v['stav_vyhodnoceni']=='A' and int(v['soutezni_rok'])>=2012]
# map call -> project prefix via CEP
cp=collections.defaultdict(collections.Counter)
for r in allP:
  if r['verejna_soutez']: cp[r['verejna_soutez']][re.match(r'^[0-9]?[A-Z]+',r['kod_projektu']).group(0) if re.match(r'^[0-9]?[A-Z]+',r['kod_projektu']) else '']+=1
calls=[]
for v in V:
  pre=cp[v['kod_souteze']].most_common(1)[0][0] if cp[v['kod_souteze']] else ''
  p=v['program']; s=SUBN.get(pre,'') if p in('LT','LU') else ''
  if not s and p in ('LT','LU'):
    m=re.search(r'(LT[A-Z]+|LU)\d*$',v['kod_souteze']); s=v['kod_souteze']
  calls.append(dict(code=v['kod_souteze'],prog=p,sub=s,year=int(v['soutezni_rok']),rec=int(v['pocet_dorucenych_navrhu'] or 0),ev=int(v['pocet_hodnocenych_navrhu'] or 0),fund=int(v['pocet_podporovanych_projektu'] or 0),alloc=round(f(v['pridelena_ucelova_podpora'])/1e6,1),offer=round(f(v['soutezene_financni_prostredky'])/1e6,1),first=v['prvni_rok'],last=v['posledni_rok']))
calls.sort(key=lambda c:(c['year'],c['code']))
used=sorted({p[1] for p in projs}|{c['prog'] for c in calls})
progs={k:dict(cs=PROG[k]['nazev_cesky'],en=PROG[k]['nazev_anglicky'],g=grp(k),start=PROG[k]['zacatek'],end=PROG[k]['konec']) for k in used if k in PROG}
out=dict(units=ulist,projects=projs,calls=calls,progs=progs,annual=ANN)
json.dump(out,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(ulist),len(projs),len(calls))
