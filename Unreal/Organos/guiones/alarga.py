# Las dos valvas mitrales del atlas son bajas. Se prolongan por el borde libre hasta lo publicado:
# anterior 26,3 +- 3,7 mm en hombres y posterior 13,4 mm en P2 (Candir 2025, corazones frescos).
# En las comisuras casi no se alargan (ahi miden 6-8 mm).
import subprocess,os,shutil
from receta import *
from valvas import BL
FALTA={1937:1.0,1947:.35}      # cm en el centro
GR=(.075,.05)                  # semigrosor en la raiz y en el borde, cm (1,5 a 1 mm)
def tira(h,falta,meta):
    b=h.borde.copy()
    for _ in range(4): b[1:-1]=(b[:-2]+2*b[1:-1]+b[2:])/4
    u=np.linspace(0,1,70);x=np.linspace(0,1,len(b));B=np.stack([np.interp(u,x,b[:,k]) for k in range(3)],1)
    T=np.gradient(B,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    a=meta-B.mean(0);a-=a@L*L;d=uni(-L+.35*uni(a));W=12;V=[];N=[]
    lar=falta*np.sin(np.pi*np.clip((u+.04)/1.08,0,1))**.6
    for j in range(W):
        w=j/(W-1);q=B+L*.22*(1-w)+np.outer(lar*w,d);V.append(q);n=np.cross(T,d);N.append(n/np.linalg.norm(n,axis=1)[:,None]*(GR[0]+(GR[1]-GR[0])*w))
    V=np.array(V);N=np.array(N);n=len(u);P=np.vstack([(V+N).reshape(-1,3),(V-N).reshape(-1,3)]);F=[];o=n*W
    q=lambda a,b,c_,d_:F.extend([[a,b,c_],[a,c_,d_]])
    for j in range(W-1):
        for i in range(n-1): k=j*n+i;q(k,k+1,k+n+1,k+n);q(o+k,o+k+n,o+k+n+1,o+k+1)
    for i in range(n-1): q(i,o+i,o+i+1,i+1);k=(W-1)*n+i;q(k,k+1,o+k+1,o+k)
    for j in range(W-1): k=j*n;q(k,k+n,o+k+n,o+k);k+=n-1;q(k,o+k,o+k+n,k+n)
    return P,np.array(F)
if __name__=='__main__':
    al=dedos(376);pm=lee(D+'papilar_pm.obj')[0];meta=(al[0][al[2]].mean(0)+pm[dedos(374)[2]].mean(0))/2
    t=D+'tmp';os.makedirs(t,exist_ok=True)
    for i in FALTA:
        shutil.copy(D+'%d.atlas.txt'%i,D+'%d.obj'%i);h=Hoja(i,EJ);v,f=tira(h,FALTA[i],meta)
        graba(t+'/%d.crudo.obj'%i,np.vstack([h.v,v]),np.vstack([h.f,f+len(h.v)]))
    x=subprocess.run([BL,'-b','--factory-startup','-noaudio','-P',os.path.abspath('alisa_bl.py'),'--',os.path.abspath(t)],capture_output=True,text=True,creationflags=subprocess.CREATE_NO_WINDOW|0x4000)
    print('\n'.join(l for l in (x.stdout+x.stderr).splitlines() if 'VALVA' in l or 'Error' in l))
    from mallas import mide
    for i in FALTA: v,f=lee(t+'/%d.obj'%i);m=mide(v/100,f);print(i,'abiertos',m['abiertos'],'raros',m['raros'],'vol %.2f'%m['vol']);shutil.copy(t+'/%d.obj'%i,D+'%d.obj'%i)
