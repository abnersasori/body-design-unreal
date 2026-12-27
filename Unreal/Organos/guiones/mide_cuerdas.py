# Las cuerdas ya vienen dentro de la malla de cada valva. Se cuentan cortando
# por debajo del cuerpo de la valva: cada lazo cerrado del corte es una cuerda.
import numpy as np
from corta import obj, ejes, corte
from relleno import lazos
c,L,r,ap,ba=ejes();HP=(ap-ba);HP/=np.linalg.norm(HP)   # hacia la punta
H={'valvula_mitral':'mitral (las dos valvas)','valvula_tricuspide':'tricuspide (las tres valvas)'}
for n,nom in H.items():
    v,_=obj(n);t=(v-c)@HP;lo,hi=t.min(),t.max()
    print('\n%s: alto total %.1f mm'%(nom,(hi-lo)*10))
    for fr in (.45,.6,.75,.88):
        cq=c+HP*(lo+(hi-lo)*fr)
        Lz=lazos(corte(n,cq,HP))
        if not Lz: continue
        D=[]
        for q in Lz:
            q2=np.c_[(q-cq)@r,(q-cq)@np.cross(L,r)]
            D.append(2*np.sqrt(abs(np.cross(q2,np.roll(q2,-1,0)).sum()/2)/np.pi))  # diametro de igual area
        D=np.array(D)*10
        print('  a %2d%% de la altura: %2d piezas, diametro %.2f mm (de %.2f a %.2f)'%(fr*100,len(D),np.median(D),D.min(),D.max()))
print('\nPublicado: unas 22,6 cuerdas marginales por valva (11 a 35, Gunnal, 116 corazones);')
print('diametro aproximado 0,45 mm; largo 15 a 20 mm (Millington-Sanders).')
