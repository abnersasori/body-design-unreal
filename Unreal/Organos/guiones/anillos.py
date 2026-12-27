# Anillos de mitral y tricuspide, y donde quedan las puntas de los papilares.  python anillos.py malla | malla/lleno
import sys,os,json,numpy as np
from mide_corazon import lee,B,ejes_de
def anillo(vs,L):
    """borde alto de las valvas: por cada angulo, el punto mas alejado del centro en la mitad de arriba"""
    v=np.vstack(vs);c=v.mean(0);W=np.linalg.svd(v-c,full_matrices=False)[2];n=W[2]*np.sign(W[2]@L)
    for _ in range(3):
        a=W[0]-(W[0]@n)*n;a/=np.linalg.norm(a);b=np.cross(n,a);x,y=(v-c)@a,(v-c)@b;t=np.arctan2(y,x);q=[]
        for k in np.arange(-np.pi,np.pi,np.pi/24):
            m=np.abs(np.angle(np.exp(1j*(t-k))))<np.pi/24;d=np.hypot(x[m],y[m])
            if m.any(): q.append(v[m][d.argmax()])
        q=np.array(q);c=q.mean(0);n=np.linalg.svd(q-c,full_matrices=False)[2][2];n*=np.sign(n@L)
    return q,c,n
def anc(q,c,n):
    a=np.linalg.svd(q-c,full_matrices=False)[2][0];b=np.cross(n,a);x,y=(q-c)@a*10,(q-c)@b*10;ar=abs((x*np.roll(y,-1)-y*np.roll(x,-1)).sum())/2
    return np.ptp(x),np.ptp(y),ar/100,np.linalg.norm(q-np.roll(q,-1,0),axis=1).sum()*10
if __name__=='__main__':
    d=os.path.join(B,sys.argv[1]);V=d+'/valvas/';vi=lee(d+'/cavidad_vi.obj')[0];vd=lee(d+'/cavidad_vd.obj')[0];c,L,r=ejes_de(vi,vd)
    for nom,I,ps in (('mitral',(1937,1947),('atlas_376','papilar_pm')),('tricuspide',(1938,1948,1951),('atlas_375','atlas_377','atlas_378'))):
        q,o,n=anillo([lee(V+'%d.obj'%i)[0] for i in I],L);a=anc(q,o,n);print('%s: %.0f x %.0f mm, area %.1f cm2, perimetro %.0f mm'%(nom,*a))
        J=json.load(open(V+'cuerdas_%s.json'%nom))
        for p in ps:
            v=lee(V+p+'.obj')[0];h=(o-v)@n*10;k=h.argmin();an=q[((q-lee(V+'%d.obj'%I[0])[0].mean(0))**2).sum(1).argsort()[:8]].mean(0)
            print('   %-11s largo %.0f mm; punta mas alta a %.0f mm del plano del anillo, %.0f mm del borde del anillo de la valva anterior'%(p,np.linalg.norm(np.ptp(v@np.linalg.svd(v-v.mean(0),full_matrices=False)[2].T,axis=0)[0])*10,h[k],np.linalg.norm(v[k]-an)*10))
