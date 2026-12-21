# Earliest GitHub push (server time) whose commit contains each freeze commit. Usage: python3 -I push_order.py <repo> <pushlog.tsv>
import subprocess,sys
repo,log=sys.argv[1:3]
F={'18':'ad2ed0a','19':'a725956','20 (re-freeze)':'f9de804','20b':'8f90129','20b crash fix':'e6fc0fd','21a':'a32d4d9','21c':'6fbc64f','22 v1':'8b64364','20c':'dd3c2f3','20d pilot':'ddae1e6','20d main + 22 v2':'0cd45f8','22b':'d0a0a4d','23 notes':'398d7e2','23 code':'f8b88aa'}
P=[l.rstrip('\n').split('\t') for l in open(log)][1:]
def anc(a,b): return subprocess.run(['git','-C',repo,'merge-base','--is-ancestor',a,b],stderr=subprocess.DEVNULL).returncode==0
for r,c in F.items():
    d=subprocess.run(['git','-C',repo,'show','-s','--format=%cI',c],capture_output=True,text=True).stdout.strip()
    hit=next(((t,b,a) for t,k,b,_,a in P if k!='branch_deletion' and anc(c,a)),None)
    print(r,c,'commit',d,'first push',hit)
