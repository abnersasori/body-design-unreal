# Repaso del corazon lleno, antes de tejer las cuerdas (lo llama llena_corazon.py; se puede repetir):
#  1 alisa los pliegues que el llenado abre en la cara interna de la pared  2 saca de la pared los picos de las cavidades
#  3 devuelve a cada papilar el volumen del atlas (al alargarse tiene que adelgazar)
import os,shutil,numpy as np
from mide_corazon import lee,vol,B,Rejilla,ejes_de
from infla import graba,subdivide
from guia import cerca
from cruces import cross
SAL=B+'/malla/lleno';VS=SAL+'/valvas';VA=B+'/malla/valvas'
PLIEGUES=[(3.98,44.05,5.54),(4.0,43.35,5.52),(6.80,43.33,5.90),(-.83,43.07,.94)]      # cm
def norm(v,f):
    n=np.zeros_like(v);k=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3): np.add.at(n,f[:,i],k)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def media(v,f):
    s=np.zeros_like(v);c=np.zeros(len(v))
    for a,b in((0,1),(1,2),(2,0)):
        for i,j in((a,b),(b,a)): np.add.at(s,f[:,i],v[f[:,j]]);np.add.at(c,f[:,i],1)
    return s/np.maximum(c,1)[:,None]
def main():
    EJE=ejes_de(lee(B+'/malla/cavidad_vi.obj')[0],lee(B+'/malla/cavidad_vd.obj')[0])[1]
    p=SAL+'/pared_ventriculo.obj';v,f=lee(p);v0=v.copy();w=np.zeros(len(v))
    for q in PLIEGUES: w=np.maximum(w,np.clip(1.6-np.linalg.norm(v0-q,axis=1)/.32,0,1))
    for _ in range(5): v=v+(w*.5)[:,None]*(media(v,f)-v)
    d=v-v0;l=np.linalg.norm(d,axis=1);v=v0+d*np.minimum(1,.07/np.maximum(l,1e-9))[:,None]      # nunca mas de 0,7 mm
    d=np.linalg.norm(v-v0,axis=1)*10;graba(p,v,f);print('pared: %d vertices alisados, hasta %.2f mm; volumen %.2f -> %.2f'%((d>.01).sum(),d.max(),vol(v0,f),vol(v,f)))
    R=Rejilla(v.min(0)-.3,v.max(0)+.3,.02);X=R.llena(v,f)
    for k in('cavidad_vi','cavidad_vd'):
        a,g=lee(SAL+'/%s.obj'%k)
        if k=='cavidad_vi' and len(g)<3000: a,g=subdivide(a,g)
        b=a.copy();i=np.where(R.mira(X,a))[0];d=np.zeros_like(a)
        for j in i:
            q=cerca(a[j],v,f);l=np.linalg.norm(q-a[j])
            if .025<l<.15: d[j]=q-a[j]                      # solo lo que se mete mas de 0,25 mm
        i=np.where(d.any(1))[0];d0=d.copy()
        for _ in range(5): d=.9*media(d,g);d[i]=d0[i]          # los vecinos acompanan, para que no quede arruga
        b=a+d
        for _ in range(12):                                  # arrugas que hayan quedado
            h=cross(b,g,b,g,True)
            if not len(h): break
            z=np.zeros(len(b));z[np.unique(g[h.ravel()])]=1;z=np.maximum(z,media(np.c_[z,z,z],g)[:,0]);b=b+(.5*z)[:,None]*(media(b,g)-b)
        graba(SAL+'/%s.obj'%k,b,g);print(k,'%d vertices sacados de la pared, hasta %.2f mm; volumen %.1f -> %.1f'%(len(i),np.linalg.norm(b-a,axis=1).max()*10,vol(a,g),vol(b,g)))
    for k in('atlas_376','papilar_pm','atlas_375','atlas_377','atlas_378'):
        a,g=lee(VS+'/%s.obj'%k);meta=vol(*lee(VA+'/%s.obj'%k));e=a.copy()
        for _ in range(60): e=media(e,g)                     # la malla encogida hacia su propio eje
        e=a+(e-a)-((e-a)@EJE)[:,None]*EJE                    # solo de ancho: la punta no baja
        lo,hi=0.,.6
        for _ in range(25): t=(lo+hi)/2;lo,hi=(t,hi) if vol(a+t*(e-a),g)>meta else (lo,t)
        b=a+t*(e-a)
        graba(VS+'/%s.obj'%k,b,g);print('%-11s %.2f -> %.2f mL (atlas %.2f); se acerca a su eje un %.0f %%, hasta %.1f mm'%(k,vol(a,g),vol(b,g),meta,t*100,np.linalg.norm(b-a,axis=1).max()*10))
    for n in('pared_ventriculo','cavidad_vi','cavidad_vd'): shutil.copy(SAL+'/%s.obj'%n,VS)
if __name__=='__main__': main()
