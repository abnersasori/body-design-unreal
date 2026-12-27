# Dibuja sin ventana los paseos de la red sobre las mallas reales y los pasa a ffmpeg. video.py salida.mp4  |  video.py foto t1 t2 ...
import sys,re,subprocess,moderngl
from ver import *
from PIL import Image,ImageDraw,ImageFont
W,H_=1920,1080; FPS=30
c=moderngl.create_standalone_context(); c.enable(moderngl.DEPTH_TEST)
VS='''#version 330
in vec3 p; in vec3 n; in vec4 w; in vec4 e; uniform float T; uniform vec3 QI,QD; uniform vec2 H,K,A; uniform float dz,dx; uniform mat4 V; uniform float F[17]; uniform bool som;
out vec3 N,P,O; flat out float g; out float act;
vec2 R(vec2 v,float a){float s=sin(a),k=cos(a);return vec2(v.x*k-v.y*s,v.x*s+v.y*k);}
void main(){ vec3 q=w.w>0.?QI:QD; vec2 g2=p.yz; vec2 k=H+R(K-H,q.x),a=k+R(A-K,q.y);
 vec2 r=H+R(g2-H,mix(T,q.x,w.x)); float an=mix(T,q.x,w.x); if(w.y>0.){r=k+R(g2-K,mix(q.x,q.y,w.y));an=mix(q.x,q.y,w.y);} if(w.z>0.){r=a+R(g2-A,mix(q.y,q.z,w.z));an=mix(q.y,q.z,w.z);}
 vec3 z=vec3(p.x,r.x+dx,r.y+dz); if(som){float h=z.z+85.8; z=vec3(z.x+h*.35,z.y-h*.25,-85.7);} P=z;O=p; N=vec3(n.x,R(n.yz,an)); g=e.x; act=F[int(e.y+.5)]; gl_Position=V*vec4(z,1.); }'''
FS='''#version 330
in vec3 N,P,O; flat in float g; in float act; uniform vec3 ojo; uniform bool som; out vec4 o;
float h3(vec3 p){return fract(sin(dot(floor(p),vec3(12.9898,78.233,37.719)))*43758.5);}
float ru(vec3 p){vec3 f=fract(p);f=f*f*(3.-2.*f);float r=0.;for(int i=0;i<8;i++){vec3 d=vec3(i&1,(i>>1)&1,(i>>2)&1);vec3 m=mix(1.-f,f,d);r+=m.x*m.y*m.z*h3(floor(p)+d);}return r;}
void main(){ if(som){o=vec4(.012,.012,.016,1.);return;} vec3 n=normalize(N),v=normalize(ojo-P); if(dot(n,v)<0.)n=-n;
 float fib=ru(vec3(O.x*5.,O.y*5.,O.z*.5)),man=ru(O*.35); vec3 b=g<.5?mix(vec3(.62,.50,.34),vec3(.78,.68,.50),man):g<1.5?mix(vec3(.085,.010,.010),vec3(.20,.026,.022),fib*.7+man*.3):vec3(.62,.60,.54);
 vec3 em=vec3(0); if(g>.5&&g<1.5&&act>0.){float a=sqrt(clamp(act,0.,1.));b=mix(b,vec3(.95,.28,.03),smoothstep(.2,.85,a)*.9);em=vec3(1.1,.30,.03)*a*a*a*.6;}
 vec3 l1=normalize(vec3(.75,.5,.9)),l2=normalize(vec3(.6,-.9,.25)),l3=normalize(vec3(-.8,-.2,.6)); vec3 hv=normalize(l1+v);
 float d1=max(dot(n,l1),0.),d2=max(dot(n,l2),0.),d3=max(dot(n,l3),0.),fr=pow(1.-max(dot(n,v),0.),3.); float ro=g<.5?22.:46.;
 vec3 col=b*(d1*vec3(2.5,2.3,2.1)+d2*vec3(.35,.45,.65)+d3*vec3(.5,.6,.9)+.16+.1*n.z)+pow(max(dot(n,hv),0.),ro)*(.35+.3*fib)*vec3(1.,.95,.9)+fr*vec3(.10,.13,.20)+em;
 col=(col*(2.51*col+.03))/(col*(2.43*col+.59)+.14); o=vec4(pow(clamp(col,0.,1.),vec3(1./2.2)),1.); }'''
pr=c.program(vertex_shader=VS,fragment_shader=FS)
ps=c.program(vertex_shader='''#version 330
in vec2 p; uniform mat4 V; out vec2 P; uniform float cy; void main(){P=vec2(p.x,p.y+cy);gl_Position=V*vec4(P,-85.8,1.);}''',fragment_shader='''#version 330
in vec2 P; uniform float cy; out vec4 o; void main(){vec2 g=abs(fract(P/50.-.5)-.5)/fwidth(P/50.);float l=1.-min(min(g.x,g.y),1.);float d=length(P-vec2(0,cy));float f=exp(-d*d/90000.);vec3 c=vec3(.035,.037,.045)+f*vec3(.075,.08,.095);c=mix(c,c*2.1+.015,l*.6);o=vec4(mix(vec3(.022,.023,.03),c,exp(-d*d/500000.)),1.);}''')
qd=ps and c.vertex_array(ps,[(c.buffer(np.array([[-1500,-1500],[1500,-1500],[-1500,1500],[1500,1500]],'f4').tobytes()),'2f','p')])
MU=['glúteo mayor','psoas|il[ií]aco','recto femoral','b[ií]ceps femoral|semitendinoso|semimembranoso','vasto','gastrocnemio|gemelo','sóleo','tibial anterior']
VA=[]; cuenta={}
for gi,s in ((0,'hueso'),(1,'musculo'),(2,'union'),(2,'fascia')):
    p,k,t=carga(s); x,y,z=p.T; ax=abs(x); wh=1-ss(-5,5,z-(-8+(ax-2)*1.45)); wh=np.where(ax>19,0,wh); wk=ss(-35,-43.5,z); wa=ss(-75,-81,z)
    if s=='hueso':
        fe=np.isin(k,FE); ti=np.isin(k,TI); ro=np.isin(k,RO); pie=(z<-70)&~ti; pie=np.isin(k,np.unique(k[pie])); wh=np.where(fe|ti|ro|pie,1,0); wk=np.where(ti|pie,1,np.where(ro,.6,0)); wa=np.where(pie,1,0)
    f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); n=np.zeros_like(p)
    for i in range(3): np.add.at(n,t[:,i],f)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; e=np.zeros((len(p),4)); e[:,0]=gi
    if s=='musculo':
        for q in np.unique(k):
            nm=J['nom'][q].lower()
            for m,r in enumerate(MU):
                if re.search(r,nm): v=k==q; e[v,1]=1+m+(0 if x[v].mean()>0 else 8); cuenta.setdefault(m,[]).append(J['nom'][q])
    e[:,1]=np.where(e[:,1]>0,e[:,1],0); d=np.c_[p,n,wh,wk,wa,np.where(x>0,1.,-1.),e].astype('f4'); VA.append(c.vertex_array(pr,[(c.buffer(d.tobytes()),'3f 3f 4f 4f','p','n','w','e')],c.buffer(t.astype('u4').tobytes())))
class Paseo:
    def __init__(s,f):
        s.d=np.loadtxt(f); D=s.d; n=len(D); s.dz=np.array([apoya(r[:7]) for r in D]); s.dx=np.zeros(n); pt=np.zeros((n,4))
        for i,r in enumerate(D):
            for q in range(2):
                k,a=cadena(r[0],*r[1+3*q:4+3*q])
                for j,b in enumerate(((-7.5,-85.8),(13,-85.8))): pt[i,2*q+j]=(a+R(np.array(b)-An,r[3+3*q]))[0]
        for i in range(1,n):   # el pie que carga no resbala
            L=D[i,7:11]*(D[i-1,7:11]>5); s.dx[i]=s.dx[i-1]+(-(L*(pt[i]-pt[i-1])).sum()/L.sum() if L.sum()>20 and not D[i,27] else (s.dx[i-1]-s.dx[i-2] if i>1 and not D[i,27] else 0))
        z=np.convolve(np.pad(s.dz,4,'edge'),np.ones(9)/9,'valid'); s.dz=np.maximum(z,s.dz-.0); s.cx=np.convolve(np.pad(s.dx,30,'edge'),np.ones(61)/61,'valid')
    def en(s,t):
        i=min(max(t/.016,0),len(s.d)-1.001); a=int(i); u=i-a; g=lambda v:v[a]*(1-u)+v[a+1]*u; return g(s.d),g(s.dz),g(s.dx),g(s.cx)
def mira(o,b,fov,asp,des=0):
    f=(b-o)/np.linalg.norm(b-o); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); M=np.eye(4); M[0,:3]=r; M[1,:3]=u; M[2,:3]=-f; M[:3,3]=-M[:3,:3]@o; h=1/np.tan(np.radians(fov)/2); n,l=5,4000; P=np.array([[h/asp,0,-des,0],[0,h,0,0],[0,0,(l+n)/(n-l),2*l*n/(n-l)],[0,0,-1,0]]); return P@M
ms=c.framebuffer([c.renderbuffer((W,H_),4,samples=4)],c.depth_renderbuffer((W,H_),samples=4)); fb=c.framebuffer([c.renderbuffer((W,H_),4)])
def cuadro(vis):   # vis: lista de (paseo, t, x0, ancho, giro, distancia, alto, brilla)
    ms.use(); c.viewport=(0,0,W,H_); c.scissor=None; c.clear(.022,.023,.03,1)
    for pa,t,x0,an,gi,di,al,br in vis:
        d,dz,dx,cx=pa.en(t); ms.viewport=(x0,0,an,H_); ms.scissor=(x0,0,an,H_); b=np.array([0,cx-2,al]); a=np.radians(gi); o=b+di*np.array([np.cos(a),np.sin(a),.12]); V=mira(o,b,30,an/H_,.22 if di==250 else 0).T.astype('f4').tobytes()
        ps['V'].write(V); ps['cy'].value=float(cx); qd.render(moderngl.TRIANGLE_STRIP)
        pr['T'].value=d[0]; pr['QI'].value=tuple(d[1:4]); pr['QD'].value=tuple(d[4:7]); pr['H'].value=tuple(H); pr['K'].value=tuple(Kn); pr['A'].value=tuple(An); pr['dz'].value=dz; pr['dx'].value=dx; pr['V'].write(V); pr['ojo'].value=tuple(o); pr['F'].write(np.r_[0,d[11:27]*br].astype('f4').tobytes())
        for so in (True,False):
            pr['som'].value=so
            for v in VA: v.render()
    ms.scissor=None; c.copy_framebuffer(fb,ms); return Image.frombytes('RGB',(W,H_),fb.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM)
L=lambda n,b=0:ImageFont.truetype('C:/Windows/Fonts/'+('seguisb.ttf' if b else 'segoeui.ttf'),n)
C_='../camina/'; SA,CA,RE=[Paseo(C_+f) for f in('p_sana.txt','p_cae.txt','p_rec.txt')]
NO=['Glúteo','Psoas','Recto femoral','Isquios','Vastos','Gemelo','Sóleo','Tibial']; DUR=30
def escena(t):
    if t<10:
        im=cuadro([(SA,2+t,0,W,18-1.2*t,430,-2,.0)]); g=ImageDraw.Draw(im); g.text((70,56),'Camina con sus propios músculos',font=L(52,1),fill=(240,240,240)); g.text((70,124),'Velocidad real. El movimiento no está dibujado: lo aprendió la red.',font=L(30),fill=(180,184,195))
    elif t<19:
        u=2+(t-10)*.3; im=cuadro([(SA,u,0,W,8,250,-42,1)]); g=ImageDraw.Draw(im); g.text((70,56),'Qué músculo tira en cada momento',font=L(52,1),fill=(240,240,240)); g.text((70,124),'Tres veces más lento. Naranja: más fuerza.',font=L(30),fill=(180,184,195)); f=SA.en(u)[0][11:19]; g.text((70,560),'Pierna izquierda',font=L(28,1),fill=(225,225,230))
        for i,n in enumerate(NO):
            y=612+i*48; g.text((70,y),n,font=L(26),fill=(200,203,212)); g.rounded_rectangle((270,y+10,530,y+28),6,fill=(44,46,56)); w=int(260*min(1,f[i])); w>8 and g.rounded_rectangle((270,y+10,270+w,y+28),6,fill=(255,128,36))
    else:
        u=t-19; im=cuadro([(p,u,640*i,640,14,500,-6,1) for i,p in enumerate((SA,CA,RE))]); g=ImageDraw.Draw(im)
        for i,(a,b) in enumerate((('Sana','Llega toda la señal'),('Derrame','Pierna izquierda: menos señal y sin control fino'),('Después de practicar','Mismo daño: camina con otro paso'))): g.text((640*i+44,50),a,font=L(42,1),fill=(240,240,240)); g.text((640*i+44,108),b,font=L(26),fill=(180,184,195)); i and g.line((640*i,0,640*i,H_),fill=(60,62,72),width=2)
    g.text((70,1024),'Simulación. Los brazos van fijos y se mueve en un solo plano.',font=L(22),fill=(125,128,140)); return im
if __name__=='__main__':
    if sys.argv[1]=='foto':
        print({NO[m]:len(v) for m,v in cuenta.items()}); 
        for t in sys.argv[2:]: escena(float(t)).resize((960,540)).save(f'v_{t}.png')
    else:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H_}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
        for i in range(DUR*FPS): p.stdin.write(escena(i/FPS).tobytes())
        p.stdin.close(); print('ffmpeg',p.wait())
