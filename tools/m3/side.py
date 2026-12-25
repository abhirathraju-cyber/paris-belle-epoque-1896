"""Side streets inside the brief's boundary that no way ran along on 24 December: joined piece to piece out of the city's street file, cut where a way is ridden already, with the ground they need. Writes tools/m3/side.json.  python3 tools/m3/side.py <list of streets from open.py>"""
import json,math,sys
exec(open('tools/m3/gaps.py').read().split('out=[]')[0].replace("import glob","import glob",1)) # ways, B, S(treets), ds, inr
G={'A':"Rue Beautreillis|Rue Castex|Rue de la Cerisaie|Rue Charles V|Rue des Lions Saint-Paul|Rue du Petit Musc|Rue de Lesdiguières|Rue Jacques Cœur|Rue Crillon|Rue de l'Arsenal|Rue de la Bastille|Rue Jean Beausire|Rue des Tournelles|Rue de Béarn|Rue des Minimes|Rue du Foin|Rue de Turenne|Rue de Sévigné|Rue d'Ormesson|Rue de Jarente|Rue Necker|Rue Caron|Place du Marché Sainte-Catherine|Rue de Lobau|Rue Saint-Gilles|Rue Villehardouin",
'B':"Rue de Saintonge|Rue Debelleyme|Rue Payenne|Rue Elzévir|Rue de Poitou|Rue de Normandie|Rue Béranger|Rue Pastourelle|Rue de la Perle|Rue du Roi Doré|Rue Sainte-Anastase|Rue des Coutures Saint-Gervais|Rue Barbette|Rue du Perche|Rue du Pont aux Choux|Rue Commines|Rue Froissart|Rue Saint-Claude|Rue des Arquebusiers|Rue des Haudriettes|Rue de Braque|Rue de Beauce|Rue du Forez|Rue Portefoin|Rue Caffarelli|Rue Charles-François Dupuis|Rue de la Corderie|Rue Charlot|Rue des Guillemites|Rue des Blancs-Manteaux|Rue du Bourg Tibourg|Rue Sainte-Croix de la Bretonnerie|Rue du Trésor|Rue des Mauvais Garçons|Rue du Roi de Sicile|Rue de la Verrerie|Rue Pecquay|Rue de Thorigny|Place de Thorigny|Rue du Parc Royal|Rue de Moussy|Rue Aubriot|Rue Pavée|Rue du Plâtre",
'D':"Rue Meslay|Rue Notre-Dame-de-Nazareth|Rue du Vertbois|Rue Volta|Rue Montgolfier|Rue Vaucanson|Rue Conté|Rue Borda|Rue des Fontaines du Temple|Rue Sainte-Élisabeth|Rue Réaumur|Rue Bailly",
'E':"Rue Beaubourg|Rue du Renard|Rue Simon-le-Franc|Rue Geoffroy l'Angevin|Rue Michel le Comte|Rue de Montmorency|Rue Chapon|Rue des Gravilliers|Rue au Maire|Rue des Vertus|Rue du Grenier Saint-Lazare|Rue aux Ours|Rue du Bourg l'Abbé|Rue Cunin Gridaine|Rue Greneta|Rue Quincampoix|Rue de la Reynie|Rue Aubry le Boucher|Rue des Lombards|Rue Nicolas Flamel|Rue Pernelle|Rue Saint-Bon|Rue de la Coutellerie|Rue de la Tacherie|Rue Adolphe Adam|Rue Saint-Merri|Rue du Cloître Saint-Merri|Rue Maubuée|Rue de Venise|Rue de Venise ?|Rue du Poirier|Rue des Juges Consuls|Rue de la Corroierie ?|Rue des Petits-Champs ?|Rue des Vieilles-Étuves ?",
'F':"Rue Amelot|Boulevard Voltaire|Rue de Malte|Rue Saint-Sabin|Rue de Crussol|Rue Oberkampf|Rue d'Angoulême|Rue du Grand Prieuré|Rue Rampon|Rue Pelée|Rue Saint-Sébastien|Rue du Chemin Vert|Rue Daval|Rue Alphonse Baudin|Rue Scarron|Avenue de la République"}
GR={n:g for g,v in G.items() for n in v.split('|')}
def d2(a,b): return math.dist(a,b)
out=[];miss=set(GR)
for name,g in GR.items():
    P=[[list(p) for p in s['line']] for s in S if s['name']==name]
    if not P: continue
    miss.discard(name); w=max(s.get('width') or 0 for s in S if s['name']==name)
    # joined, longest first, always the straightest going on
    P.sort(key=lambda l:-sum(map(d2,l,l[1:]))); ch=[]
    while P:
        o=P.pop(0); go=True
        while go:
            go=False
            for i,q in enumerate(P):
                n=o+q[1:] if d2(o[-1],q[0])<4 else o+q[::-1][1:] if d2(o[-1],q[-1])<4 else q[:-1]+o if d2(o[0],q[-1])<4 else q[::-1][:-1]+o if d2(o[0],q[0])<4 else None
                if n: o=n; P.pop(i); go=True; break
        ch.append(o)
    for l in ch:
        s=[l[0]]
        for a,b in zip(l,l[1:]):
            n=max(1,round(d2(a,b)/2)); s+=[[a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n] for j in range(1,n+1)]
        corner={tuple(p) for p in l}; ok=[inr(p,B) and min(ds(p,a,b) for a,b in segs)>7 for p in s]; ex=[any(ok[max(0,i-6):i+7]) for i in range(len(s))]; k=-1
        for i,f in enumerate(ex+[False]):
            if f and k<0:k=i
            if not f and k>=0:
                if sum(ok[k:i])*2>14:
                    q=[p for j,p in enumerate(s[k:i],k) if j in(k,i-1) or tuple(p) in corner]
                    out.append(dict(group=g,name=name,w=w,line=[[round(v,1) for v in p] for p in q]))
                k=-1
# parallel twins of one name (both carriageways of today's map): keep the longer
keep=[]
for o in sorted(out,key=lambda o:-sum(map(d2,o['line'],o['line'][1:]))):
    if any(k['name']==o['name'] and sum(min(ds(p,a,b) for a,b in zip(k['line'],k['line'][1:]))<9 for p in o['line'])>len(o['line'])*.7 for k in keep): continue
    keep.append(o)
cnt={}
for o in sorted(keep,key=lambda o:(o['group'],o['name'],o['line'][0])):
    cnt[o['name']]=cnt.get(o['name'],0)+1; o['key']=f"{o['name']}|s{cnt[o['name']]}"
keep.sort(key=lambda o:(o['group'],o['key']))
# ground: tiles of 32 m within 40 m of the lines that no piece of ground holds yet
RE=d['rects']+[dict(x0=a,z0=b,x1=c,z1=e) for a,b,c,e in ((-1600,-928,-1248,-704),(-1440,-704,-1248,-640),(-1504,-1216,-1120,-928))]+[dict(x0=-608,z0=-448,x1=256,z1=256)]
have=lambda X,Z: any(r['x0']<=X*32<r['x1'] and r['z0']<=Z*32<r['z1'] for r in RE)
tiles={}
for o in keep:
    for a,b in zip(o['line'],o['line'][1:]):
        n=max(1,round(d2(a,b)/8))
        for j in range(n+1):
            x,z=a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n
            for X in range(math.floor((x-36)/32),math.floor((x+36)/32)+1):
                for Z in range(math.floor((z-36)/32),math.floor((z+36)/32)+1):
                    if not have(X,Z): tiles.setdefault((X,Z),o['group'])
rects=[]
for g in 'ABDEF':
    T={t for t,v in tiles.items() if v==g}
    while T:
        best=None
        for (X,Z) in T:
            w=1
            while (X+w,Z) in T: w+=1
            m=w;h=0
            while m>0:
                r=0
                while r<m and (X+r,Z+h) in T: r+=1
                m=min(m,r)
                if not m: break
                h+=1
                if best is None or m*h>best[0]: best=(m*h,X,Z,m,h)
        _,X,Z,m,h=best; T-={(X+i,Z+j) for i in range(m) for j in range(h)}; rects.append(dict(group=g,x0=X*32,z0=Z*32,x1=(X+m)*32,z1=(Z+h)*32))
json.dump(dict(about="Side streets inside the brief's boundary, out of the city's street file, and the ground they need. Made by tools/m3/side.py; read by areas.ts and stretch.ts",streets=keep,rects=rects),open(sys.argv[1],'w'),ensure_ascii=False,indent=0)
print('missing',miss); 
for g in 'ABDEF': print(g,len([o for o in keep if o['group']==g]),round(sum(sum(map(d2,o['line'],o['line'][1:])) for o in keep if o['group']==g)),'m',len([r for r in rects if r['group']==g]),'rects',sum((r['x1']-r['x0'])*(r['z1']-r['z0']) for r in rects if r['group']==g)/1e4,'ha')
for o in keep:
    if o['group']=='A': print(o['key'],o['w'],o['line'][0],o['line'][-1],len(o['line']))
