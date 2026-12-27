# De las cuerdas del atlas se aprovecha lo que si vale: desde que punto del borde
# de la valva hasta que dedo del musculo papilar va cada una.
import numpy as np
from separa import *
PAP={'mitral':(374,376),'tricuspide':(375,377,378)}
NOMP={374:'VI, junto al tabique',376:'VI, lateral',375:'VD anterior',377:'VD posterior',378:'VD septal'}
def dentro(p,v,f):
    a,b,d=v[f[:,0]]-p,v[f[:,1]]-p,v[f[:,2]]-p;la,lb,ld=[np.linalg.norm(x,axis=1) for x in (a,b,d)]
    w=2*np.arctan2(np.einsum('ij,ij->i',a,np.cross(b,d)),la*lb*ld+np.einsum('ij,ij->i',a,b)*ld+np.einsum('ij,ij->i',b,d)*la+np.einsum('ij,ij->i',a,d)*lb)
    return abs(w.sum()/(4*np.pi))>.5
def cerca(p,v,f):
    """Punto mas cercano de una malla (con muestreo fino de cada triangulo)."""
    k=np.argsort(np.linalg.norm(v[f].mean(1)-p,axis=1))[:40];g=np.linspace(0,1,13);B=np.array([(x,y,1-x-y) for x in g for y in g if x+y<=1.0001])
    q=np.einsum('bk,tkd->tbd',B,v[f[k]]).reshape(-1,3);j=np.linalg.norm(q-p,axis=1).argmin();return q[j]
def dedos(i):
    v,f=malla(i);A=vecinos(v,f);t=(v-c)@L
    return v,f,[k for k in range(len(v)) if all(t[k]>=t[j] for j in A[k])]
def guia(i):
    val=HOJAS[i].split()[0];s=separa(i);M=[(k,)+dedos(k) for k in PAP[val]]
    # las patas y donde tocan musculo
    v,D,A=s['v'],s['D'],s['A'];pat=np.where(s['patas'])[0];sp=set(pat.tolist())
    toca={}
    for x in pat:
        for k,pv,pf,pd in M:
            if dentro(v[x],pv,pf): toca[int(x)]=k
    return s,M,toca
if __name__=='__main__':
    for k in NOMP:
        v,f,d=dedos(k);print(k,NOMP[k],'dedos en',[v[x].round(2).tolist() for x in d],'altura',[round(float((v[x]-c)@L)*10,1) for x in d])
    for i,n in HOJAS.items():
        s,M,toca=guia(i);print('\n',n)
        for g in grupos(list(toca),s['A']):
            p=s['v'][g];pp=p[((p-c)@L).argmax()];print('   entra en',NOMP[toca[int(g[0])]],'por',pp.round(2),'(%d vertices)'%len(g))
        for x in s['puntas']:
            k=min(M,key=lambda m:np.linalg.norm(cerca(x,m[1],m[2])-x));print('   punta',x.round(2),'a %.1f mm de %s'%(np.linalg.norm(cerca(x,k[1],k[2])-x)*10,NOMP[k[0]]))
