# Del corazon promedio de Rodero 2021 (King's College, Zenodo 4593739, CC BY 4.0) saca paredes y cavidades en cm:
#   externo/king_promedio/malla/*.obj  y  king.npz con los tetraedros y las coordenadas del ventriculo
import os,io,sys,numpy as np
from collections import defaultdict
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');K=B+'/externo/king_promedio'
def lee_vtk(p):
    n=lambda h,k,t: np.fromstring(b' '.join(h.readline() for _ in range(k)),t,sep=' ')
    with open(p,'rb') as h:
        for _ in range(4): h.readline()
        a=int(h.readline().split()[1]);P=n(h,a,float).reshape(-1,3);D={}
        while True:
            l=h.readline()
            if not l: break
            s=l.split()
            if not s: continue
            if s[0]==b'CELL_TYPES':
                m=int(s[1]);assert (n(h,m,int)==10).all()
            elif s[0]==b'CELLS': T=n(h,int(s[1]),int).reshape(-1,5)[:,1:]
            elif s[0]==b'VECTORS':
                for _ in range(m): h.readline()
            elif s[0]==b'SCALARS': h.readline();k=s[1].decode().split('.')[0];D[k]=n(h,m if k=='ID' else a,float)
    return P,T,D['ID'].astype(int),{k:D[k] for k in D if k!='ID'}
def borde(P,T):
    """caras que solo toca un tetraedro, mirando hacia fuera"""
    F=np.vstack([T[:,[1,2,3]],T[:,[0,3,2]],T[:,[0,1,3]],T[:,[0,2,1]]]);O=np.concatenate([T[:,0],T[:,1],T[:,2],T[:,3]])
    s=np.sort(F,1).astype(np.int64);k=(s[:,0]*len(P)+s[:,1])*len(P)+s[:,2];_,i,c=np.unique(k,return_index=True,return_counts=True);i=i[c==1];f=F[i]
    a=np.einsum('ij,ij->i',np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),P[O[i]]-P[f[:,0]]);f[a>0]=f[a>0][:,::-1];return f
def trozos(f,n):
    l=np.arange(n)
    while True:
        o=l.copy();m=l[f].min(1)
        for k in range(3): np.minimum.at(l,f[:,k],m)
        l=l[l]
        if (l==o).all(): break
    c=l[f[:,0]];u,k=np.unique(c,return_counts=True);return [f[c==x] for x in u[np.argsort(-k)]]
def compacta(P,f): u,i=np.unique(f,return_inverse=True);return P[u],i.reshape(-1,3)
def graba(p,v,f):
    with open(p,'w') as h: np.savetxt(h,v,'v %.5f %.5f %.5f');np.savetxt(h,f+1,'f %d %d %d')
V=lambda P,f:np.einsum('ij,ij->i',P[f[:,0]],np.cross(P[f[:,1]],P[f[:,2]])).sum()/6
if __name__=='__main__':
    P,T,ID,U=lee_vtk(K+'/abierto/average.vtk');P=P/10;print('puntos',len(P),'tetraedros',len(T),'cm',P.min(0).round(1),P.max(0).round(1))
    vt=np.abs(np.einsum('ij,ij->i',P[T[:,1]]-P[T[:,0]],np.cross(P[T[:,2]]-P[T[:,0]],P[T[:,3]]-P[T[:,0]])))/6
    for k in range(1,25): m=ID==k;print('etiqueta %2d  %8.2f mL  centro'%(k,vt[m].sum()),(P[T[m]].mean(1).mean(0)).round(1) if m.any() else '-')
    np.savez(K+'/king.npz',P=P,T=T,ID=ID,**U)
    for i,f in enumerate(trozos(borde(P,T),len(P))): print('superficie',i,'caras',len(f),'volumen %.2f mL'%V(P,f),'centro',P[np.unique(f)].mean(0).round(1))
    # a nuestros ejes: x izquierda, y arriba, z delante (el tomografo da x izquierda, y atras, z arriba)
    Q=np.c_[P[:,0],P[:,2],-P[:,1]];os.makedirs(K+'/malla',exist_ok=True);S=trozos(borde(P,T),len(P));N={}
    for f in S[1:5]:
        g=f[:,::-1];c=P[np.unique(f)].mean(0);d={k:np.linalg.norm(P[T[ID==i]].mean(1).mean(0)-c) for i,k in ((1,'cavidad_vi'),(2,'cavidad_vd'),(3,'cavidad_ai'),(4,'cavidad_ad'))};n=min(d,key=d.get);assert n not in N;N[n]=1;graba(K+'/malla/%s.obj'%n,*compacta(Q,g))
    for n,k in (('pared_ventriculo',(1,2)),('musculo_vi',(1,)),('musculo_vd',(2,)),('pared_auricula_izq',(3,)),('pared_auricula_der',(4,)),('aorta',(5,)),('tronco_pulmonar',(6,)),('plano_mitral',(7,)),('plano_tricuspide',(8,)),('plano_aortico',(9,)),('plano_pulmonar',(10,))):
        t=T[np.isin(ID,k)];v,f=compacta(Q,borde(P,t));graba(K+'/malla/%s.obj'%n,v,f);print(n,len(f),'%.1f mL'%V(v,f))
