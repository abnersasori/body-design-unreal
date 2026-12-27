# Grosor de la pared izquierda por zonas, el mismo metodo en los tres corazones.  python compara_pared.py CARPETA nombre  -> temporal .npz
#   anillos: altura sobre el eje largo; sectores de 60 grados: 0 = centro del tabique, 90 = delante (e2)
import sys,os,numpy as np
from mide_corazon import *
SEC=['tabique','ant-tab','ant-lat','lateral','inf-lat','inf-tab']
def pega(p,v,f,k=60):
    """distancia minima exacta de cada punto a la malla"""
    T=v[f];C=T.mean(1);o=np.empty(len(p))
    for i in range(0,len(p),200):
        q=p[i:i+200];d=((q*q).sum(1)[:,None]+(C*C).sum(1)-2*q@C.T);j=np.argpartition(d,k,1)[:,:k];a,b,c=(T[j][:,:,x] for x in range(3));q=q[:,None]
        ab,ac,n=b-a,c-a,None;n=np.cross(ab,ac);nn=(n*n).sum(-1)+1e-30;w=q-a;g=(np.cross(ab,w)*n).sum(-1)/nn;e=(np.cross(w,ac)*n).sum(-1)/nn;ok=(g>=0)&(e>=0)&(g+e<=1)
        D=np.where(ok,(w*n).sum(-1)**2/nn,np.inf)
        for x,y in((a,b),(b,c),(c,a)): s=y-x;t=np.clip(((q-x)*s).sum(-1)/((s*s).sum(-1)+1e-30),0,1);D=np.minimum(D,((x+t[...,None]*s-q)**2).sum(-1))
        o[i:i+200]=np.sqrt(D.min(1))
    return o
if __name__=='__main__':
    d=os.path.join(B,sys.argv[1]);R=mide(d,False);p,G,S,h=R['mapa'];vi=lee(d+'/cavidad_vi.obj');vd=lee(d+'/cavidad_vd.obj');c,L,r=ejes_de(vi[0],vd[0]);e2=np.cross(L,r);a=np.degrees(np.arctan2((p-c)@e2,(p-c)@r));s=np.round(a/60).astype(int)%6
    M=np.full((3,6),np.nan)
    for i,(x,y) in enumerate(((.67,.88),(.33,.62),(.08,.33))):
        for j in range(6):
            m=(h>x)&(h<y)&(s==j)&np.isfinite(G)
            if m.sum()>5: M[i,j]=np.median(G[m])
    # la punta: grosor minimo de la pared alrededor del extremo de la cavidad
    W=lee(d+'/pared_ventriculo.obj');z=(vi[0]-c)@L;b=c+L*z.min();v=vi[0][np.argsort((vi[0]-c)@L)][:max(12,len(vi[0])//60)]
    w=W[0][((W[0]-c)@L)<z.min()+.6];ax=w[np.linalg.norm(np.cross(w-c,L),axis=1)<3];sale=((ax-c)@L).min();g=np.sqrt(((v[:,None]-ax[None,((ax-c)@L)<z.min()-.05])**2).sum(2)).min(1)*10
    np.savez(os.path.join(os.environ['TEMP'],'par_%s.npz'%sys.argv[2]),M=M,p=p,G=G,S=S,h=h,c=c,L=L,r=r)
    print(sys.argv[2],'VI %.0f mL, VD %.0f'%(R['vol_cavidad_vi'],R['vol_cavidad_vd']));print('        '+' '.join('%8s'%x for x in SEC))
    for n,x in zip(('base','medio','punta'),M): print('%-7s '%n+' '.join('%8.1f'%y for y in x)+'   media %.1f'%np.nanmean(x))
    print('   extremo de la punta: minimo %.1f mm, mediana %.1f'%(g.min(),np.median(g)))
