import json,math,re,sys
R=''  # run from the project folder
d=json.load(open(R+'src/world/areas/streets.json'))
sq=lambda u,v:[-347.8+.9662*u+.2577*v,-225.1+.2577*u-.9662*v]
LOOP=[[-40,-8],[-70,-14.5],[-109,-22.8],[-146,-31],[-183,-36.5],[-214,-47],[-255,-62.5],[-306,-82],[-311.5,-90],[-297,-142],[-284,-191],[-280,-207],sq(68,6.7),sq(12,6.7),sq(6.7,12),sq(6.7,126),sq(12,133.3),sq(70,133.3),[-187,-321.5],[-131,-309],[-60,-291.5],[-47,-280],[-36,-240],[-28,-190],[-21,-142],[-20,-106],[-26,-66],[-32,-36],[-40,-8]]
ways=[LOOP]+[w['way'] if isinstance(w,dict) else w for w in d['ways']]
B=[[-1690,-470],[-1480,-365],[-1320,-290],[-1050,-120],[-840,0],[-560,190],[-250,470],[-60,420],[60,60],[80,-300],[215,-900],[130,-1250],[-40,-1560],[-290,-1660],[-480,-1700],[-800,-1640],[-1140,-1660],[-1300,-1225],[-1450,-836],[-1545,-600],[-1650,-540]]
def inr(p,r):
    c=False
    for i in range(len(r)):
        a,b=r[i-1],r[i]
        if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: c=not c
    return c
segs=[(a,b) for w in ways for a,b in zip(w,w[1:])]
def ds(p,a,b):
    x,z=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*x+(p[1]-a[1])*z)/((x*x+z*z) or 1))); return math.hypot(p[0]-a[0]-x*t,p[1]-a[1]-z*t)
import glob
S=[];seen=set()
for f in glob.glob(R+'raw/m3/world/a*.json')+glob.glob(R+'raw/m4/world/b?-*.json')+[R+'src/world/city.json']:
    if 'gaps' in f: continue
    try: st=json.load(open(f)).get('streets',[])
    except Exception as e: print(f,e); continue
    for s in st:
        k=(s['name'],tuple(map(round,s['line'][0])),tuple(map(round,s['line'][-1])))
        if k in seen: continue
        seen.add(k); S.append(s)
out=[]
for s in S:
    l=[]
    for i,b in enumerate(s['line']):
        if i:
            a=s['line'][i-1]; n=max(1,round(math.dist(a,b)/2)); l+=[[a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n] for j in range(1,n+1)]
        else: l.append(b)
    fr=[inr(p,B) and min(ds(p,a,b) for a,b in segs)>7 for p in l]+[False]; k=-1
    for i,f in enumerate(fr):
        if f and k<0:k=i
        if not f and k>=0:
            L=sum(math.dist(l[j],l[j+1]) for j in range(k,i-1))
            if L>14: out.append(dict(name=s['name'],w=s.get('width'),L=round(L),a=[round(v) for v in l[k]],b=[round(v) for v in l[i-1]],line=[l[k]]+[q for q in s['line'] if q in l[k:i]]+[l[i-1]]))
            k=-1
json.dump(out,open(sys.argv[1],'w')); g={}
for o in out: g.setdefault(o['name'],[]).append(o)
print(len(g),sum(o['L'] for o in out))
for k in sorted(g,key=str): print(k,' | '.join(f"{o['L']}m w{o['w']} {o['a']}>{o['b']}" for o in g[k]))
