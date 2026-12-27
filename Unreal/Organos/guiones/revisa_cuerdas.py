# Comprueba las cuerdas: numeros, grosor real, largo, y que no atraviesen musculo ni otras valvas.
import json,sys
from receta import *
from mallas import mide
J={n:json.load(open(D+'cuerdas_%s.json'%n)) for n in ('mitral','tricuspide') if len(sys.argv)<2 or n==sys.argv[1]}
VAL={'mitral':(1937,1947),'tricuspide':(1938,1948,1951)}
CAV={'mitral':corta.obj('cavidad_vi'),'tricuspide':corta.obj('cavidad_vd')};MUS=corta.obj('pared_ventriculo')
pm=lee(D+'papilar_pm.obj');PAPS={'mitral':[lee(D+'atlas_376.obj'),pm],'tricuspide':[lee(D+'atlas_%d.obj'%k) for k in (375,377,378)]}
for n in ([sys.argv[1]] if len(sys.argv)>1 else VAL):
    H={i:lee(D+'%d.obj'%i) for i in VAL[n]};X=J[n];m=mide(*(lambda q:(q[0]/100,q[1]))(lee(D+'cuerdas_%s.obj'%n)));print('\n==',n,len(X),'cuerdas; malla abiertos',m['abiertos'],'tri',m['tri'])
    for i in H: P_=[p for x in X for p in x['puntas'] if p[0]==i];print('  ',HOJAS[i],'puntas',len(P_),{z:sum(p[1]==z for p in P_) for z in ('borde','rugosa','basal')})
    g={}
    for x in X: g.setdefault((x['t'],x['o']),[]).append(x['largo'])
    for k,v in sorted(g.items()): print('   %-10s de %-8s %2d, largo %.0f mm (%.0f-%.0f)'%(*k,len(v),np.mean(v),min(v),max(v)))
    r=[l[1]*20 for x in X for l in x['lineas'] if l[2]];print('   ramas finales %.2f mm de mediana (%.2f-%.2f)'%(np.median(r),min(r),max(r)))
    mal=[]
    for x in X:
        for P,R,fin,nace in x['lineas']:
            P=np.array(P);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];tot=l[-1]
            for u in np.arange(.08,tot,.12):
                if nace and u<.3: continue
                if fin and tot-u<.15: continue
                p=np.array([np.interp(u,l,P[:,k]) for k in range(3)])
                for i,h in H.items():
                    if dentro(p,*h): mal.append((x['n'],'valva %d'%i))
                for q in PAPS[n]:
                    if dentro(p,*q): mal.append((x['n'],'papilar'))
                if not dentro(p,*CAV[n]) and dentro(p,*MUS): mal.append((x['n'],'pared'))
    from collections import Counter;print('   atraviesan:',dict(Counter(mal)) or 'ninguna')
