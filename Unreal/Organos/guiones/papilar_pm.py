# El atlas trae un papilar izquierdo pegado al tabique (pieza 374). Ahi no nace ninguno:
# el posteromedial nace en la pared inferior (segmento 10: 143 de 148 TC, Van Laethem 2025).
# Se gira la misma pieza alrededor del eje del ventriculo hasta ese segmento y se asienta en
# la pared. No se cambia su forma. La pieza original no se toca.
import numpy as np
from guia import *
import corta
from valvas import graba
e1=r;e2=np.cross(L,r);CAV=corta.obj('cavidad_vi');PAR=corta.obj('pared_ventriculo')
O=c+(-3.1*e1-1.2*e2)/10            # centro del ventriculo a la altura de los papilares
def gira(v,g):
    a=np.radians(g);d=v-O;x=d@e1;y=d@e2
    return O+np.outer(x*np.cos(a)-y*np.sin(a),e1)+np.outer(x*np.sin(a)+y*np.cos(a),e2)+np.outer(d@L,L)
def angulo(p): return np.degrees(np.arctan2((p-O)@e2,(p-O)@e1))
def frac(v,f,n=250,s=3):
    g=np.random.default_rng(s);lo,hi=v.min(0),v.max(0);k=a=b=0
    while k<n:
        p=lo+(hi-lo)*g.random(3)
        if dentro(p,v,f): k+=1;a+=dentro(p,*CAV);b+=dentro(p,*PAR)
    return a/k,b/k
GIRO=-85        # deja el centro a -78 grados: segmento inferior de este corazon = -62 a -126
if __name__=='__main__':
    v,f,dd=dedos(374);w,g,da=dedos(376);x=gira(v,GIRO)
    graba('../malla/valvas/papilar_pm.obj',x,f)
    print('angulo',angulo(x.mean(0)).round(),'AL',angulo(w.mean(0)).round(),'puntas a',[round(float(np.linalg.norm(p-w[da][0])*10)) for p in x[dd]],'mm; en cavidad/musculo',frac(x,f))
