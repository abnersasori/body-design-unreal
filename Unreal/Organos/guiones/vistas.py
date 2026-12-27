import numpy as np
from PIL import Image, ImageDraw, ImageFont
from corta import obj, ejes
from pinta3d import render
FO='@BODY_DESIGN_ROOT@/Unreal/Organos/fotos'
c,L,r,ap,ba=ejes()          # L apunta de la punta a la base: la base va arriba
cen=(ap+ba)/2
n4=np.cross(L,r);n4/=np.linalg.norm(n4)
G=[('pared_ventriculo',(178,68,62),1),('pared_auricula_izq',(172,98,118),1),('pared_auricula_der',(148,98,128),1),
   ('papilares',(208,114,94),1),('valvula_mitral',(248,228,168),1),('valvula_tricuspide',(248,228,168),1),
   ('valvula_aortica',(246,210,118),1),('valvula_pulmonar',(246,210,118),1),
   ('aorta',(224,148,120),1),('tronco_pulmonar',(110,150,230),1),('cavas',(96,150,230),1),
   ('venas_pulmonares',(214,120,120),1),('coronarias',(230,90,68),1),('venas_cardiacas',(90,134,228),1)]
def rot(u,eje,a):
    eje=eje/np.linalg.norm(eje)
    return u*np.cos(a)+np.cross(eje,u)*np.sin(a)+eje*(eje@u)*(1-np.cos(a))
def t(im,txt,sub=''):
    d=ImageDraw.Draw(im);f=lambda s,b=1: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf'%('b' if b else ''),s)
    d.text((26,22),txt,(240,236,236),f(40))
    if sub: d.text((26,74),sub,(188,184,188),f(27,0))
    return im
W=1400
V=[]
# 1. entero, de frente
t(render(G,cen-n4*45,cen,L,W,W,26.),'El corazon entero','por delante, con sus arterias').save(FO+'/v1.png')
# 2. abierto por el plano de cuatro camaras
t(render(G,cen-n4*45,cen,L,W,W,24.,plano=(cen,-n4)),'Abierto por el plano de cuatro camaras','se ven los dos ventriculos por dentro').save(FO+'/v2.png')
# 3. acercamiento al ventriculo izquierdo con las cuerdas
ci=obj('cavidad_vi')[0].mean(0)
t(render(G,ci-n4*26+r*4,ci,L,W,W,13.,plano=(ci+n4*0.5,-n4)),'Dentro del ventriculo izquierdo','musculos papilares, cuerdas y valvula mitral').save(FO+'/v3.png')
# 4. desde la base, mirando hacia abajo a las cuatro valvulas
cb=ba-(ap-ba)*.06
t(render(G,cb+L*20,cb,r,W,W,13.,plano=(cb,L)),'Las cuatro valvulas desde arriba','quitada la base, mirando hacia la punta').save(FO+'/v4.png')
# 5 y 6. girado
for k,a in ((5,np.pi*.55),(6,np.pi*1.1)):
    nn=rot(n4,L,a)
    t(render(G,cen-nn*45,cen,L,W,W,26.),'El corazon girado %d grados'%int(np.degrees(a))).save(FO+'/v%d.png'%k)
o=Image.new('RGB',(760*3,760*2),(16,14,16))
for i in range(6): o.paste(Image.open(FO+'/v%d.png'%(i+1)).resize((760,760)),((i%3)*760,(i//3)*760))
o.save(FO+'/hoja_v.png');print(FO+'/hoja_v.png')
