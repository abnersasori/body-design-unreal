# Cortes rellenos + medida del grosor de la pared. El grosor NO se mide a ojo:
# se lanzan rayos desde el centro de la cavidad y se mira donde entra y sale el musculo.
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from corta import obj, ejes, corte, COL
M='@BODY_DESIGN_ROOT@/Unreal/Organos/malla'; FO=M+'/../fotos'
def lazos(S,e=1e-4):
    """Encadena los segmentos sueltos del corte en curvas cerradas."""
    if not len(S): return []
    k=np.round(S.reshape(-1,3)/e).astype('i8');_,idx,inv=np.unique(k,axis=0,return_index=True,return_inverse=True)
    pts=S.reshape(-1,3)[idx];inv=inv.reshape(-1,2)
    ad={}
    for a,b in inv:
        if a==b: continue
        ad.setdefault(a,[]).append(b);ad.setdefault(b,[]).append(a)
    vis=set();out=[]
    for s in ad:
        if s in vis: continue
        c=[s];vis.add(s);p=-1;q=s
        while True:
            n=[x for x in ad.get(q,()) if x!=p and x not in vis]
            if not n: break
            p,q=q,n[0];vis.add(q);c.append(q)
        if len(c)>2: out.append(pts[c])
    return out
def pinta(nrm,ex,ey,c,tit,sal,R=20.,W=1400,orden=None,notas=()):
    H=W;im=Image.new('RGB',(W,H),(14,11,13));d=ImageDraw.Draw(im,'RGBA')
    fo=lambda s,b=0: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf'%('b' if b else ''),s)
    px=lambda p:(W/2+((p-c)@ex)/R*W, H/2-((p-c)@ey)/R*W)
    O=orden or ['pared_ventriculo','pared_auricula_izq','pared_auricula_der','cavidad_vi','cavidad_vd',
       'cavidad_ai','cavidad_ad','aorta','tronco_pulmonar','cavas','venas_pulmonares','papilares',
       'valvula_mitral','valvula_tricuspide','valvula_aortica','valvula_pulmonar','coronarias','venas_cardiacas','seno_coronario']
    for n in O:
        if n not in COL: continue
        L=lazos(corte(n,c,nrm));col=COL[n]
        for q in L:
            P=[px(p) for p in q]
            if len(P)<3: continue
            d.polygon(P,(*col,235 if 'cavidad' in n else 255))
    for n in O:
        if n not in COL: continue
        for q in lazos(corte(n,c,nrm)):
            P=[px(p) for p in q];d.line(P+[P[0]],(10,8,9),2)
    d.text((26,22),tit,(240,234,234),fo(38,1))
    y=78
    for t,col in notas: d.text((26,y),t,col,fo(27,1));y+=38
    d.line([(W-200,H-56),(W-200+W/R,H-56)],(255,255,255),4);d.text((W-200,H-96),'1 cm',(255,255,255),fo(24,1))
    im.save(sal);return im
def grosor(c,L,r,t=.55,n=72):
    """Grosor del musculo a lo largo de un corte transversal, en 72 direcciones."""
    e1,e2=r,np.cross(L,r);cc=c+L*0  # el centro del corte
    v,_=obj('cavidad_vi');ap=v[((v-c)@L).argmin()];ba=v[((v-c)@L).argmax()]
    if ap[1]>ba[1]: ap,ba=ba,ap
    cc=ba+(ap-ba)*t
    Sw=corte('pared_ventriculo',cc,L);Sc=corte('cavidad_vi',cc,L)
    if not len(Sc): return None
    ci=np.array([(s[0]+s[1])/2 for s in Sc]).mean(0)
    def cruces(S,u):
        R=[]
        for a,b in S:
            pa=((a-ci)@e1,(a-ci)@e2);pb=((b-ci)@e1,(b-ci)@e2)
            na=pa[0]*u[1]-pa[1]*u[0];nb=pb[0]*u[1]-pb[1]*u[0]
            if na*nb<0:
                w=na/(na-nb);p=(pa[0]+(pb[0]-pa[0])*w,pa[1]+(pb[1]-pa[1])*w);s=p[0]*u[0]+p[1]*u[1]
                if s>0: R.append(s)
        return sorted(R)
    G=[]
    for k in range(n):
        a=2*np.pi*k/n;u=(np.cos(a),np.sin(a))
        w=cruces(Sw,u);q=cruces(Sc,u)
        if len(w)>=2 and q: G.append((np.degrees(a),q[0],w[0],w[-1],w[-1]-w[0] if len(w)==2 else None))
    return G,cc
if __name__=='__main__':
    c,L,r,ap,ba=ejes();n4=np.cross(L,r);n4/=np.linalg.norm(n4)
    G,cc=grosor(c,L,r,.55)
    g=np.array([x[4] for x in G if x[4] is not None])
    print('grosor del musculo en el corte medio: %d direcciones, mediana %.2f cm, de %.2f a %.2f'%(len(g),np.median(g),g.min(),g.max()))
    pinta(n4,r,L,c,'Corte de cuatro camaras',FO+'/f_4c.png',22.,
          notas=[('rojo: ventriculo y auricula izquierdos',(236,120,110)),('azul: derechos',(96,150,230)),('amarillo: valvulas',(248,224,150))])
    pinta(r,np.cross(L,r),L,c,'Corte de dos camaras',FO+'/f_2c.png',22.)
    for t,nom in ((.35,'base'),(.55,'medio'),(.75,'punta')):
        cq=ba+(ap-ba)*t
        pinta(L,r,np.cross(L,r),cq,'Corte transversal: %s'%nom,FO+'/f_%s.png'%nom,16.)
    o=Image.new('RGB',(700*3,700*2),(14,11,13))
    for i,n in enumerate(['f_4c','f_2c','f_base','f_medio','f_punta']):
        o.paste(Image.open(FO+'/'+n+'.png').resize((700,700)),((i%3)*700,(i//3)*700))
    o.save(FO+'/hoja_relleno.png');print(FO+'/hoja_relleno.png')
