# Deja en malla/lleno/ el corazon al final del llenado (los ventriculos llenos, las auriculas recien vaciadas).
#   python llena_corazon.py            calcula el flujo y mueve todo (3 procesos ocultos)
# Volumenes, hombres sanos, resonancia (Kawel-Boehm 2020 y 2025):
#   izquierdo 147 +- 33 mL de sangre (2025, n=6213) mas 5 de papilares, que en el modelo van dentro de la cavidad
#   derecho   163 +- 27 (2020, tabla 9) mas 5 de papilares
#   auricula izquierda 32 +- 9 y derecha 50 +- 17: su MINIMO, que es lo que tienen cuando el ventriculo esta lleno
import sys,os,json,time,subprocess,numpy as np
from infla import *
SAL=os.path.join(B,'malla','lleno');VS=SAL+'/valvas'
META={'cavidad_vi':152,'cavidad_vd':168,'cavidad_ai':34,'cavidad_ad':54}
SUBE={'atlas_376':3,'papilar_pm':6,'atlas_375':6,'atlas_377':4,'atlas_378':3}      # mm
KA,KD=3.,.6       # reparto elegido entre cuatro: mas llenado hacia la punta (la punta adelgaza mas que la base) y lejos del tabique
def peso_de(M):
    vi=M['cavidad_vi'][0];c,L,r=ejes_de(vi,M['cavidad_vd'][0]);z=(vi-c)@L;lo,hi=z.min(),z.max()
    def peso(k,p):
        if k=='cavidad_vi': return np.exp(-KA*(((p-c)@L-lo)/(hi-lo)-.5))
        if k=='cavidad_vd': d=np.sqrt(((p[:,None]-vi[None,::4])**2).sum(2)).min(1);return np.exp(KD*(d-d.mean()))
        return np.ones(len(p))
    return peso
def sitio(k): return VS+'/%s.obj'%(k[6:] if k.startswith('valva_') else 'atlas_'+k[8:] if k.startswith('papilar_3') else k) if k.startswith(('valva_','papilar')) else SAL+'/%s.obj'%k
if __name__=='__main__':
    os.makedirs(VS,exist_ok=True);M=carga();F=SAL+'/flujo.npz'
    if len(sys.argv)<2:
        t=time.time();H=llena(M,META,peso_de(M));np.savez(F,A=[h[0] for h in H],A2=[h[1] for h in H],Q=[h[2] for h in H]);print('flujo %.0f s'%(time.time()-t))
        o=sorted(M,key=lambda k:-len(M[k][0]));G=[[],[],[]];n=[0,0,0]
        for k in o: i=int(np.argmin(n));G[i].append(k);n[i]+=len(M[k][0])
        X=[subprocess.Popen([sys.executable,os.path.abspath(__file__)]+g,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,creationflags=subprocess.CREATE_NO_WINDOW|0x4000,env=dict(os.environ,OPENBLAS_NUM_THREADS='2')) for g in G]
        for x in X: print(x.communicate()[0],end='')
        # Los papilares se alargan al relajarse: la punta sube y la base no se mueve. Sin esto las cuerdas, que apenas
        # ceden, tendrian que estirarse un 18 %. Izquierdos: hasta dejar la punta a 21-23 mm del anillo (Candir 2025).
        # Derechos: lo que se habia alejado del anillo al llenar.
        L=ejes_de(M['cavidad_vi'][0],M['cavidad_vd'][0])[1]
        for k,mm in SUBE.items():
            v,f=lee(VS+'/%s.obj'%k);z=(v@L-(v@L).min())/np.ptp(v@L);graba(VS+'/%s.obj'%k,v+(z*z*(3-2*z)*mm/10)[:,None]*L,f)
        import repasa;repasa.main()            # pliegues, picos y volumen de los papilares
        import shutil                          # para las fotos: las paredes al lado de las valvas, y la misma camara que el atlas
        for n in ('pared_ventriculo','cavidad_vi','cavidad_vd'): shutil.copy(SAL+'/%s.obj'%n,VS)
        m=lambda *k:np.vstack([lee(VS+'/%s.obj'%x)[0] for x in k]).mean(0).tolist();c,L_,r=ejes_de(M['cavidad_vi'][0],M['cavidad_vd'][0])
        json.dump(dict(L=L_.tolist(),r=r.tolist(),e2=np.cross(L_,r).tolist(),c=c.tolist(),mit=m('1937','1947','atlas_376','papilar_pm'),tri=m('1938','1948','1951','atlas_375','atlas_377','atlas_378')),open(VS+'/camara.json','w'))
        E=dict(os.environ,CORAZON='lleno',PYTHONIOENCODING='utf8')
        for x in [subprocess.Popen([sys.executable,'receta.py',n],cwd=os.path.dirname(os.path.abspath(__file__)),env=E,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,creationflags=subprocess.CREATE_NO_WINDOW|0x4000) for n in ('mitral','tricuspide')]: print(x.communicate()[0][:400])
    else:
        z=np.load(F);H=list(zip(z['A'],z['A2'],z['Q']))
        for k in sys.argv[1:]:
            v,f=M[k];w=mueve(v,H);d=np.linalg.norm(w-v,axis=1)*10
            if len(f): graba(sitio(k),w,f);print('%-20s volumen %7.2f -> %7.2f   se mueve %.0f-%.0f mm'%(k,vol(v,f),vol(w,f),d.min(),d.max()))
            else: np.save(SAL+'/%s.npy'%k,w)
