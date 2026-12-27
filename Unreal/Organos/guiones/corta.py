# Corta el corazon con un plano y lo dibuja. El plano no se elige a ojo:
# el eje largo sale del propio ventriculo izquierdo (su direccion mas alargada),
# y el plano de cuatro camaras es el que contiene ese eje y el centro del ventriculo derecho.
import numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFont
M='@BODY_DESIGN_ROOT@/Unreal/Organos/malla'
def obj(n):
    V=[];F=[]
    for l in open(f'{M}/{n}.obj'):
        if l[0]=='v': V.append(l.split()[1:4])
        elif l[0]=='f': F.append([x.split('/')[0] for x in l.split()[1:4]])
    return np.array(V,float),np.array(F,int)-1
def ejes():
    v,_=obj('cavidad_vi'); c=v.mean(0); u,s,W=np.linalg.svd(v-c,full_matrices=False)
    L=W[0]                                   # eje largo del ventriculo izquierdo
    ap=v[((v-c)@L).argmin()];ba=v[((v-c)@L).argmax()]
    if ap[1]>ba[1]: L=-L;ap,ba=ba,ap          # que apunte de la punta hacia la base
    d,_=obj('cavidad_vd'); r=d.mean(0)-c; r=r-(r@L)*L; r/=np.linalg.norm(r)
    return c,L,r,ap,ba
def corte(n,c,nrm):
    """Segmentos donde la malla cruza el plano."""
    v,f=obj(n); d=(v-c)@nrm; S=[]
    s=d[f]; m=(s.min(1)<0)&(s.max(1)>0)
    for t in f[m]:
        p=[];dd=d[t]
        for a,b in ((0,1),(1,2),(2,0)):
            if dd[a]*dd[b]<0: p.append(v[t[a]]+(v[t[b]]-v[t[a]])*dd[a]/(dd[a]-dd[b]))
        if len(p)==2: S.append(p)
    return np.array(S) if S else np.zeros((0,2,3))
COL={'pared_ventriculo':(190,70,64),'pared_auricula_izq':(176,96,120),'pared_auricula_der':(150,96,130),
 'cavidad_vi':(226,66,66),'cavidad_vd':(70,122,220),'cavidad_ad':(64,150,210),'cavidad_ai':(236,120,110),
 'valvula_mitral':(250,232,170),'valvula_tricuspide':(250,232,170),'valvula_aortica':(248,214,120),
 'valvula_pulmonar':(248,214,120),'papilares':(214,120,96),'coronarias':(236,96,70),
 'venas_cardiacas':(96,140,230),'aorta':(228,150,120),'tronco_pulmonar':(110,150,230),
 'cavas':(96,150,230),'venas_pulmonares':(226,130,130),'seno_coronario':(96,140,230)}
def dibuja(nrm,ex,ey,c,tit,sal,W=1500,H=1500,orden=None):
    im=Image.new('RGB',(W,H),(12,10,12));d=ImageDraw.Draw(im)
    fo=lambda s,b=0: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf'%('b' if b else ''),s)
    R=22.  # cm de ancho que entran en la imagen
    px=lambda p: (W/2+((p-c)@ex)/R*W, H/2-((p-c)@ey)/R*W)
    for n in (orden or COL):
        S=corte(n,c,nrm)
        if not len(S): continue
        col=COL[n];g=4 if 'cavidad' in n else 3
        for a,b in S: d.line([px(a),px(b)],col,g)
    d.text((28,24),tit,(238,232,232),fo(40,1))
    # regla de 1 cm
    d.line([(W-180,H-60),(W-180+W/R,H-60)],(255,255,255),4);d.text((W-180,H-100),'1 cm',(255,255,255),fo(26,1))
    im.save(sal);return im
if __name__=='__main__':
    c,L,r,ap,ba=ejes()
    print('eje largo',L.round(3),'punta',ap.round(1),'base',ba.round(1),'largo %.1f cm'%np.linalg.norm(ba-ap))
    n4=np.cross(L,r);n4/=np.linalg.norm(n4)
    os.makedirs(M+'/../fotos',exist_ok=True)
    dibuja(n4,r,L,c,'Corte de cuatro camaras',M+'/../fotos/corte_4c.png')
    n2=r
    dibuja(n2,np.cross(L,r),L,c,'Corte de dos camaras',M+'/../fotos/corte_2c.png')
    for t,nom in ((.33,'base'),(.55,'medio'),(.78,'punta')):
        cc=ba+(ap-ba)*t
        dibuja(L,r,np.cross(L,r),cc,'Corte transversal: %s'%nom,M+'/../fotos/corte_%s.png'%nom)
    print('listo')
