# Dibujante 3D propio (profundidad por pixel), para mirar el interior sin abrir ninguna ventana.
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from corta import obj, ejes
M='@BODY_DESIGN_ROOT@/Unreal/Organos/malla'; FO=M+'/../fotos'
def corta_malla(v,f,c,nrm):
    """Quita lo que queda del lado positivo del plano y tapa el borde con el propio corte."""
    d=(v-c)@nrm; m=d[f]
    keep=f[(m<=0).all(1)]; mix=f[((m<0).any(1))&((m>0).any(1))]
    V=list(v);F=[list(t) for t in keep]
    for t in mix:
        dd=d[t];pos=[t[i] for i in range(3) if dd[i]>0];neg=[t[i] for i in range(3) if dd[i]<=0]
        cut=[]
        for a in neg:
            for b in pos:
                w=d[a]/(d[a]-d[b]);V.append(v[a]+(v[b]-v[a])*w);cut.append(len(V)-1)
        if len(neg)==1 and len(cut)==2: F.append([neg[0],cut[0],cut[1]])
        elif len(neg)==2 and len(cut)==2: F+=[[neg[0],cut[0],cut[1]],[neg[0],cut[1],neg[1]]]
    return np.array(V),np.array(F) if len(F) else np.zeros((0,3),int)
def render(grupos,ojo,mira,arriba,W,H,R,plano=None,fondo=(16,14,16)):
    e=mira-ojo;e=e/np.linalg.norm(e);ex=np.cross(e,arriba);ex/=np.linalg.norm(ex);ey=np.cross(ex,e)
    Z=np.full((H,W),1e9);C=np.zeros((H,W,3),np.uint8);C[:]=fondo
    luz=np.array([.4,.7,.6]);luz/=np.linalg.norm(luz)
    for nom,col,op in grupos:
        v,f=obj(nom)
        if plano is not None:
            v,f=corta_malla(v,f,*plano)
            if not len(f): continue
        q=v-ojo;x=q@ex;y=q@ey;z=q@e
        sx=W/2+x/R*W; sy=H/2-y/R*W
        a,b,cc=f[:,0],f[:,1],f[:,2]
        n=np.cross(v[b]-v[a],v[cc]-v[a]);ln=np.linalg.norm(n,axis=1);ok=ln>1e-12
        n[ok]/=ln[ok,None]
        zc=(z[a]+z[b]+z[cc])/3
        sh=np.abs(n@luz)*.72+.28
        base=np.array(col,float)
        for k in np.argsort(-zc):                    # de atras hacia delante
            if zc[k]<=0: continue
            P=np.array([[sx[a[k]],sy[a[k]]],[sx[b[k]],sy[b[k]]],[sx[cc[k]],sy[cc[k]]]])
            x0,y0=np.floor(P.min(0)).astype(int);x1,y1=np.ceil(P.max(0)).astype(int)
            x0=max(x0,0);y0=max(y0,0);x1=min(x1,W-1);y1=min(y1,H-1)
            if x1<x0 or y1<y0: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
            d0=P[1]-P[0];d1=P[2]-P[0];dn=d0[0]*d1[1]-d1[0]*d0[1]
            if abs(dn)<1e-9: continue
            px=gx-P[0,0];py=gy-P[0,1]
            u=(px*d1[1]-py*d1[0])/dn; w=(py*d0[0]-px*d0[1])/dn
            m=(u>=0)&(w>=0)&(u+w<=1)
            if not m.any(): continue
            zz=zc[k]
            mm=m&(zz<Z[y0:y1+1,x0:x1+1])
            if not mm.any(): continue
            col2=np.clip(base*sh[k],0,255)
            sub=Z[y0:y1+1,x0:x1+1];sub[mm]=zz
            cs=C[y0:y1+1,x0:x1+1]
            if op>=1: cs[mm]=col2
            else: cs[mm]=(cs[mm]*(1-op)+col2*op).astype(np.uint8)
    return Image.fromarray(C)
if __name__=='__main__':
    c,L,r,ap,ba=ejes();cen=(ap+ba)/2
    n=np.cross(L,r);n/=np.linalg.norm(n)          # plano de cuatro camaras
    G=[('pared_ventriculo',(176,66,60),1),('pared_auricula_izq',(170,96,116),1),('pared_auricula_der',(146,96,126),1),
       ('papilares',(206,112,92),1),('valvula_mitral',(246,226,166),1),('valvula_tricuspide',(246,226,166),1),
       ('valvula_aortica',(244,208,116),1),('valvula_pulmonar',(244,208,116),1),
       ('cuerdas',(252,250,236),1),('aorta',(222,146,118),1),('tronco_pulmonar',(108,148,228),1),
       ('coronarias',(228,88,66),1),('venas_cardiacas',(88,132,226),1)]
    ojo=cen-n*40+L*2
    render(G,ojo,cen,-L,1500,1500,24.,plano=(cen,-n)).save(FO+'/d_abierto.png')
    ojo2=cen-n*40-r*14
    render(G,ojo2,cen,-L,1500,1500,24.,plano=(cen+r*1.0,-n)).save(FO+'/d_abierto2.png')
    render(G,cen-n*40,cen,-L,1500,1500,26.).save(FO+'/d_entero.png')
    o=Image.new('RGB',(840*3,840),(16,14,16))
    for i,nm in enumerate(['d_entero','d_abierto','d_abierto2']):
        o.paste(Image.open(FO+'/'+nm+'.png').resize((840,840)),(i*840,0))
    o.save(FO+'/hoja_3d.png');print(FO+'/hoja_3d.png')
