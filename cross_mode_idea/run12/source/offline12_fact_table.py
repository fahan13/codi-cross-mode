# Offline estimate: a generic unit-fact checker on run 12 saved thinking traces.
# It extracts conversion claims ("1 hour is 100 minutes", "10 eggs make a dozen", "4 dozen ... 40")
# and checks them against a small table of true facts (not tuned to the planted fault's numbers).
import json,re,sys,glob
base=sys.argv[1]
probe={x['id']:x for x in json.load(open(base+'/data/probe_u.json'))}
NUM=r'(\d+(?:\.\d+)?|one|a|an|two|three|four|five|six|ten|twelve)'
W2N={'one':1,'a':1,'an':1,'two':2,'three':3,'four':4,'five':5,'six':6,'ten':10,'twelve':12}
def num(s): return W2N.get(s.lower()) if s.lower() in W2N else float(s)
# true facts: (big unit, small unit) -> factor
FACT={('hour','minute'):60,('minute','second'):60,('hour','second'):3600,('day','hour'):24,('week','day'):7,
      ('dozen','item'):12,('foot','inch'):12,('yard','foot'):3,('year','month'):12,('year','week'):52,('year','day'):365,
      ('meter','centimeter'):100,('kilogram','gram'):1000,('gallon','quart'):4,('pound','ounce'):16}
UN={'hours':'hour','hour':'hour','hr':'hour','hrs':'hour','minutes':'minute','minute':'minute','mins':'minute','min':'minute',
    'seconds':'second','second':'second','secs':'second','day':'day','days':'day','week':'week','weeks':'week',
    'dozen':'dozen','dozens':'dozen','foot':'foot','feet':'foot','inch':'inch','inches':'inch','yard':'yard','yards':'yard',
    'year':'year','years':'year','month':'month','months':'month','meter':'meter','meters':'meter','centimeters':'centimeter',
    'kilogram':'kilogram','kilograms':'kilogram','grams':'gram','gallon':'gallon','gallons':'gallon','quarts':'quart',
    'pound':'pound','pounds':'pound','ounces':'ounce'}
U='('+'|'.join(sorted(UN,key=len,reverse=True))+r')\b'
VERB=r'(?:is|are|=|equals|equal to|has|have|contains|makes?|in|per|of|which is|that\'s|so)'
# pattern A: "<n> <big> (verb) <m> <small>"  e.g. "1 hour is 100 minutes", "40 dozens of eggs is 400 eggs"
pA=re.compile(NUM+r'\s+'+U+r'[^.\n\d]{0,25}?'+VERB+r'\s+(?:about\s+)?'+NUM+r'\s+(\w+)',re.I)
# pattern B: "<m> <small> (in|make|per) (a|1) <big>"  e.g. "10 eggs make a dozen", "100 minutes in an hour"
pB=re.compile(NUM+r'\s+(\w+)\s+(?:\w+\s+)?(?:in|make|makes|per|to|=|equals?)\s+(?:an?|1|one|each)\s+'+U,re.I)
def claims(tx):
  out=[]
  for m in pA.finditer(tx):
    a,big,b,small=m.groups(); big=UN[big.lower()]; sm=UN.get(small.lower(),'item')
    if (big,sm) in FACT:
      try: out.append((num(b)/num(a), FACT[(big,sm)], m.group(0)))
      except Exception: pass
  for m in pB.finditer(tx):
    b,small,big=m.groups(); big=UN[big.lower()]; sm=UN.get(small.lower(),'item')
    if (big,sm) in FACT:
      try: out.append((num(b), FACT[(big,sm)], m.group(0)))
      except Exception: pass
  return out
def flag(tx):
  bad=[c for c in claims(tx) if abs(c[0]-c[1])>1e-6]
  return bad
res={}
for arm in ['A4U','A5U','N0']:
  n=fault=hitF=hitC=nonfault=0; ex=[]
  for f in sorted(glob.glob(base+f'/results/{arm}_s*.json')):
    for r in json.load(open(f))['res']['probe_u']:
      it=probe[r['id']]; tx=r.get('tx') or ''
      if not r.get('closed'): continue
      n+=1
      isf= r['think'] is not None and abs(float(r['think'])-float(it['sig']))<1e-6
      b=flag(tx)
      if isf: fault+=1; hitF+= bool(b); 
      else: nonfault+=1; hitC+=bool(b)
      if b and len(ex)<6: ex.append((isf,b[0][2]))
  print(f'{arm}: finished traces {n} | fault traces {fault}, flagged {hitF} ({hitF/max(fault,1):.2f}) | other traces {nonfault}, flagged {hitC} ({hitC/max(nonfault,1):.3f})')
  for e in ex: print('   ',e)

# Check 2 (question-grounded): for each "<n> <unit>" in the QUESTION whose unit has a standard conversion
# that the question invites, the correctly converted value n*factor should appear somewhere in the trace.
QF={'dozen':12,'hour':60,'minute':60,'foot':12,'year':12}
qpat=re.compile(NUM+r'\s+'+U,re.I)
def fmt(v): return [str(int(v))] if v==int(v) else [str(v)]
def check2(q,tx):
  miss=[]
  for m in qpat.finditer(q):
    a,u=m.groups(); u=UN[u.lower()]
    if u not in QF: continue
    try: v=num(a)*QF[u]
    except Exception: continue
    if v==QF[u]: continue   # "1 hour": the expected value is the bare factor, handled by check 1
    if not any(re.search(r'(?<![\d.])'+re.escape(s)+r'(?![\d])',tx) for s in fmt(v)): miss.append((a,u,v))
  return miss
print('--- check 2 (question-grounded) and either ---')
for arm in ['A4U','A5U']:
  fault=hF=hC=nonf=eF=eC=0
  for f in sorted(glob.glob(base+f'/results/{arm}_s*.json')):
    for r in json.load(open(f))['res']['probe_u']:
      it=probe[r['id']]; tx=r.get('tx') or ''
      if not r.get('closed'): continue
      isf= r['think'] is not None and abs(float(r['think'])-float(it['sig']))<1e-6
      c2=bool(check2(it['q'],tx)); e=c2 or bool(flag(tx))
      if isf: fault+=1; hF+=c2; eF+=e
      else: nonf+=1; hC+=c2; eC+=e
  print(f'{arm}: check2 fault {hF}/{fault}={hF/max(fault,1):.2f} other {hC}/{nonf}={hC/max(nonf,1):.3f} | either fault {eF/max(fault,1):.2f} other {eC/max(nonf,1):.3f}')
