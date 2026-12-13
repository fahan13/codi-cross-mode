import json,glob,collections,hashlib,os
for R in sorted(glob.glob('/tmp/z/run*'), key=lambda p:(len(p),p)):
    hs=collections.Counter(); arms=collections.defaultdict(dict); n=0
    for f in glob.glob(R+'/results/*.json')+glob.glob(R+'/rule2/results/*.json'):
        try: r=json.load(open(f))
        except Exception as e: print('BAD JSON',f); continue
        n+=1; hs[r.get('cfg_hash')]+=1
        body={k:v for k,v in r.items() if k not in ('job','seed','minutes','cfg_hash','other_seed')}
        h=hashlib.md5(json.dumps(body.get('res') or body.get('ck') or body,sort_keys=True).encode()).hexdigest()
        arms[(os.path.dirname(f),r.get('arm'))][r.get('seed')]=h
    dup=[(a[1],s) for a,d in arms.items() for s in d if list(d.values()).count(d[s])>1 and a[1] not in ('A1h',)]
    print(R.split('/')[-1],'files',n,'cfg_hash',dict(hs),'identical-across-seeds:',dup[:6])
