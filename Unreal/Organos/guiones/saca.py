# Saca las piezas del corazon a .obj (en cm, centradas) para cortarlas y dibujarlas.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mallas import *
SAL='@BODY_DESIGN_ROOT@/Unreal/Organos/malla'
os.makedirs(SAL,exist_ok=True)
G={}
def pieza(i):
    s=P[i][0]
    if s not in G: G[s]=glb(s)
    A,F=G[s];k=np.round(A['TEXCOORD_0'][:,0]).astype(int);f=F[k[F[:,0]]==i]
    u,j=np.unique(f,return_inverse=True);return A['POSITION'][u].astype(float)*100,j.reshape(-1,3)
# grupos del corazon, con el color con que se va a dibujar
GR={'pared_ventriculo':[1945],'pared_auricula_izq':[1952],'pared_auricula_der':[1953],
 'cavidad_vi':[1939],'cavidad_vd':[1940],'cavidad_ad':[1941],'cavidad_ai':[1942],
 'valvula_mitral':[1937,1947],'valvula_tricuspide':[1938,1948,1951],
 'valvula_aortica':[1943,1946,1950],'valvula_pulmonar':[1936,1944,1949],
 'papilares':[374,375,376,377,378],'tronco_pulmonar':[2140],'seno_coronario':[2124],
 'coronarias':[i for i,p in enumerate(P) if p[0]=='arteria' and p[5]==7],
 'venas_cardiacas':[i for i,p in enumerate(P) if p[0]=='vena' and p[5]==7],
 'aorta':[1257,1258],'cavas':[1675,1745],'venas_pulmonares':[i for i,p in enumerate(P) if p[0]=='vena' and 'pulmonary vein' in p[3].lower()]}
if __name__=='__main__':
    tot=[]
    for g,L in GR.items():
        V=[];F2=[];n=0
        for i in L:
            v,f=pieza(i)
            if len(f)==0: continue
            V.append(v);F2.append(f+n);n+=len(v)
        if not V: print('VACIO',g);continue
        v=np.vstack(V);f=np.vstack(F2);tot.append(v)
        with open(f'{SAL}/{g}.obj','w') as o:
            o.write(''.join('v %.4f %.4f %.4f\n'%tuple(x) for x in v))
            o.write(''.join('f %d %d %d\n'%(a+1,b+1,c+1) for a,b,c in f))
        d=mide(v/100,f);print('%-20s tri %6d  cm3 %7.1f  abiertos %d'%(g,d['tri'],d['vol'],d['abiertos']))
    C=np.vstack(tot);print('caja del corazon cm',C.min(0).round(1),C.max(0).round(1),'centro',C.mean(0).round(1))
    np.save(SAL+'/centro.npy',(C.min(0)+C.max(0))/2)
