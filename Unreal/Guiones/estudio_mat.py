# Materiales del modo Estudiar: válvulas que se mueven, células y filamentos. Lo ejecuta materiales.py (usa sus ayudas).
def uvs(m, n):
    o = []
    for i in range(n): e = ML.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1000, i * 90); e.set_editor_property('coordinate_index', i); o.append(('U%d' % i, e))
    return o
def col_(m, n, y): e = ML.create_material_expression(m, unreal.MaterialExpressionCollectionParameter, -1000, y); e.set_editor_property('collection', mpc); e.set_editor_property('parameter_name', n); return e
def cte(m, v, prop, y): k = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, y); k.set_editor_property('r', v); ML.connect_material_property(k, '', prop)
RU = 'struct RN{float h(float3 p){return frac(sin(dot(p,float3(127.1,311.7,74.7)))*43758.5453);}float n(float3 p){float3 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z);}}rn;'
# Válvulas: tres posturas guardadas en la malla; la apertura llega del motor. Después encogen con la pared, como el papilar y el anillo.
m = nuevo('M_valva'); f = vivos(m, dict(WP=ML.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -700, 1000))); U_ = uvs(m, 6); va = col_(m, 'Valv', 700)
AL = 'float al=U0.y<.5?VA.x:U0.y<1.5?VA.y:U0.y<2.5?VA.z:VA.w;'
mover = custom(m, AL + 'float3 dm=float3(U1.xy,U2.x),da=float3(U2.y,U3.xy),d=al*(4.*dm-da)+al*al*(2.*da-4.*dm);' + CORAZ + ISQ + 'float3 r=WP+d-cv;float L=max(length(r),3.),L3=L*L*L;return d+r*(pow(max(L3-DW*.2387,L3*.12),1./3.)/L-1.);', F3, 900, U_[:4] + [('VA', va)] + de(f, 'WP TI DV DVI GR'))
ML.connect_material_property(mover, '', MP.MP_WORLD_POSITION_OFFSET); ns = ML.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -700, 1200); sg = ML.create_material_expression(m, unreal.MaterialExpressionTwoSidedSign, -700, 1300)
m.set_editor_property('tangent_space_normal', False); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_SUBSURFACE)
ML.connect_material_property(custom(m, AL + 'return normalize(lerp(N,float3(U4.xy,U5.x),al));', F3, 500, [U_[0], U_[4], U_[5], ('VA', va), ('N', ns)]), '', MP.MP_NORMAL)
ML.connect_material_property(custom(m, 'float g=rn.n(WP*9.)*.6+rn.n(WP*31.)*.4;return (U0.x<.5?float3(.74,.50,.38):U0.x<1.5?float3(.86,.76,.62):float3(.34,.05,.035))*(.8+.4*g);', F3, 0, [U_[0], ('WP', f['WP'])], RU), '', MP.MP_BASE_COLOR)
ML.connect_material_property(custom(m, 'return U0.x<1.5?float3(.55,.22,.13):float3(.2,.02,.01);', F3, 300, [U_[0]]), '', MP.MP_SUBSURFACE_COLOR); cte(m, .38, MP.MP_ROUGHNESS, 200); cte(m, .55, MP.MP_OPACITY, 250); fija(m, False)
# Células. Los colores están elegidos para distinguir las partes; las bandas salen de la posición dentro del sarcómero (filamento grueso 1,6 µm de 2,15).
m = nuevo('M_celula'); U_ = uvs(m, 2); ce = col_(m, 'Celu', 400); lp = ML.create_material_expression(m, unreal.MaterialExpressionLocalPosition, -1000, 500)
ML.connect_material_property(custom(m, '''int p=(int)round(U0.x);float g=rn.n(LP*7.)*.6+rn.n(LP*23.)*.4;float3 C=float3(.5,.5,.5);
float f=frac(U1.x),d=abs(f-.5);float3 ban=lerp(float3(.72,.36,.30),float3(.36,.055,.06),smoothstep(.385,.365,d));ban=lerp(ban,float3(.50,.14,.13),smoothstep(.05,.035,d));ban=lerp(ban,float3(.24,.03,.04),smoothstep(.012,.006,d));ban=lerp(ban,float3(.13,.02,.05),smoothstep(.478,.488,d));
if(p==0){C=ban;if(U1.y<.5){float2 q=LP.yz/.055;float2 r=float2(1.,1.732);float2 a=frac(q/r)*r-r*.5,b=frac((q-r*.5)/r)*r-r*.5;float e=sqrt(min(dot(a,a),dot(b,b)));C=lerp(float3(.55,.12,.10),float3(.18,.02,.02),smoothstep(.18,.32,e)*.8);}else C*=.8+.4*rn.n(LP*float3(2.,30.,30.));}
if(p==1)C=float3(.62,.30,.09)*(.75+.5*g);if(p==2)C=float3(.78,.52,.20);if(p==3)C=float3(.12,.30,.56);if(p==4)C=float3(.20,.46,.33);if(p==5)C=float3(.62,.48,.10);if(p==6)C=float3(.66,.44,.34)*(.8+.4*g);if(p==7)C=float3(.20,.13,.36)*(.7+.6*g);
if(p==8){if(U1.x<-8.5)C=float3(.40,.09,.08);else{float y=U1.y;float mf=smoothstep(.10,.22,abs(frac(y/1.25+.12*sin(U1.x*.7))-.5));float mi=smoothstep(.16,.10,abs(frac(y/1.25+.12*sin(U1.x*.7))-.5))*step(.32,frac(U1.x*.98+floor(y/1.25)*.37));C=lerp(float3(.30,.07,.06),ban,mf);C=lerp(C,float3(.70,.36,.12),mi);}}
if(p==9)C=float3(.60,.20,.17);if(p==10)C=float3(.42,.012,.016);if(p==11)C=float3(.20,.10,.12);if(p==12)C=lerp(ban,float3(.46,.13,.11),.62)*(.85+.3*g);return C;''', F3, 0, U_ + [('LP', lp)], RU), '', MP.MP_BASE_COLOR)
# Lo que cambia en vivo: las cisternas brillan con el calcio libre calculado y la miofibrilla con la parte de puentes que tira
ML.connect_material_property(custom(m, 'int p=(int)round(U0.x);return p==5?float3(1.,.75,.12)*CE.x*3.:p==0&&U1.y>.5&&abs(frac(U1.x)-.5)<.375?float3(1.,.28,.03)*CE.z*.5:float3(0,0,0);', F3, 600, U_ + [('CE', ce)]), '', MP.MP_EMISSIVE_COLOR); cte(m, .42, MP.MP_ROUGHNESS, 200); cte(m, .35, MP.MP_SPECULAR, 250); fija(m, True)
for n, em, ru in (('M_fibra', .12, .45), ('M_guia', .8, .4)):
    m = nuevo(n); m.set_editor_property('two_sided', False); m.set_editor_property('used_with_instanced_static_meshes', True)
    c = ML.create_material_expression(m, unreal.MaterialExpressionPerInstanceCustomData3Vector, -900, 0); ML.connect_material_property(c, '', MP.MP_BASE_COLOR)
    ML.connect_material_property(custom(m, 'return C*%g;' % em, F3, 200, [('C', c)]), '', MP.MP_EMISSIVE_COLOR); cte(m, ru, MP.MP_ROUGHNESS, 400); fija(m, False)
