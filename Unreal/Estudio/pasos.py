# El recorrido del corazón: qué se ve, qué se pregunta y qué se compara en cada paso. Escribe Content/Datos/estudio.json.
# Coordenadas en cm de Unreal. sol: se cortan; ent: enteras; gho: transparentes; san: arterias con su presión.
import json,os
A=os.path.dirname(os.path.abspath(__file__)); G=A+'/../'; J=json.load(open(G+'Guiones/datos.json',encoding='utf8')); I=json.load(open(A+'/valvas.json')); N=len(J['nom'])
C={k:[round(x,2) for x in v['c']] for k,v in I.items()}; sis=lambda i:J['sis'][J['tej'][i]]; R=lambda a,b:list(range(a,b+1)); cen=J['cen']
PA=[1945,1952,1953]; COR=R(1081,1139); VEC=R(1498,1521)+[1535,1536,1540,1541,2124]; PUL=[2140,1183,1236]; AO=[1257,1258]; CAV=[1745,1675]; VP=R(1549,1625); VP=[i for i in VP if 'ulmonar' in J['nom'][i]]
CAJ=[i for i in range(N) if sis(i)=='hueso' and 30<cen[i][2]<58 and abs(cen[i][0])<17]; LUN=R(2242,2246); ART=[i for i in range(N) if sis(i)=='arteria']
CI=dict(n=[-.706,.571,.417],d=16.17); C3=dict(n=[-.823,.327,-.464],d=-22.64); CD=dict(n=[-.545,.818,.184],d=10.87)
f=lambda c:c['n']+[c['d']]
Rvp=[[5.3,-1.9,44.5,1.2,'v'],[4.2,-1.7,45.3,1.6,'v'],[2.4,-.9,45.6,4,'v'],C['mitral']+[4.2,'m'],[3.9,1.2,43.0,6,'m'],[5.0,3.6,42.3,8,'m'],[4.6,3.2,43.0,8,'a']]
Rao=[[5.3,4.2,42.2,8,'m'],[4.4,3.1,43.0,7,'a'],[3.0,2.2,45.0,4,'a'],C['aortica']+[3.0,'a'],[1.2,2.2,47.8,4.5,'a'],[.7,1.7,50.2,4.5,'a'],[1.2,.1,52.2,4,'a'],[1.7,-1.9,50.4,3.5,'a'],[1.6,-2.3,43.4,3.5,'a'],[1.6,-1.6,34,3.2,'a']]
Rve=[[-1.5,1.5,55.5,3,'v'],[-1.5,1.6,50.5,3,'v'],[-1.5,2.2,46,6,'v'],C['tricuspide']+[6,'t'],[1.0,4.1,43.2,7,'t'],[2.6,4.9,42.2,8,'t']]
Rvi=[[-1.5,1.4,33,4,'v'],[-1.5,1.7,40.5,4,'v'],[-1.6,2.1,44.4,6,'v'],C['tricuspide']+[6,'t'],[1.0,4.0,43.0,7,'t'],[2.4,4.7,42.0,8,'t']]
Rpu=[[-.6,3.0,43.8,7,'t'],[1.6,4.4,42.7,8,'t'],[2.4,5.0,44.2,7,'p'],C['pulmonar']+[4.5,'p'],[2.75,3.7,49.2,5,'p'],[2.5,1.4,49.3,5,'p']]
Rpi=Rpu+[[4.3,-.2,48.4,3,'p'],[7.2,-1.6,47.6,2,'p']]; Rpd=Rpu+[[.2,-.2,48.4,3,'p'],[-3.6,-.6,47.6,2,'p']]
et=lambda t,p,l=0:[t,*p,l]
def paso(t,col,q,r,cam,sol=(),ent=(),gho=(),san=(),corte=None,modo=0,valv=0,mundo=0,rutas=(),eti=(),vuela=None,**p): return dict(t=t,col=col,q=q,r=r,cam=cam,sol=list(sol),ent=list(ent),gho=list(gho),san=list(san),corte=corte or [],modo=modo,valv=valv,mundo=mundo,rutas=list(rutas),et=list(eti),vuela=vuela or [],pes=[p['donde'],p['fun'],p['falla'],p['sabe']])
T=lambda txt,dat=(),cur=-1,fal=-1: dict(txt=txt,dat=[list(d) for d in dat],cur=cur,fal=fal)
P=[]
P.append(paso('En el pecho',0,'¿Hacia qué lado apunta la punta del corazón?','Hacia la izquierda, abajo y adelante. Dos tercios quedan a la izquierda de la línea media.',[1.8,2,46,62,-78,6],PA,COR+VEC+AO+PUL+CAV,CAJ+LUN,modo=1,
 eti=[et('Aorta',(.7,2.2,50.5)),et('Tronco pulmonar',(2.7,4.6,49.4)),et('Aurícula derecha',(-3.0,3.5,45)),et('Ventrículo derecho',(1.5,7.3,42.6)),et('Punta',(7.3,6.1,40.9)),et('Vena cava superior',(-1.5,2.2,51.5))],
 donde=T(['Entre los dos pulmones, detrás del esternón y encima del diafragma.','Por la derecha recibe la sangre del cuerpo y por la izquierda la entrega.']),
 fun=T(['Son dos bombas juntas. Laten a la vez y mueven la misma cantidad: una hacia el pulmón y otra hacia el cuerpo.'],[(0,'menos de 120/80'),(1,'4 a 8'),(22,'60 a 100')],0),
 falla=T(['Ponte de pie: parte de la sangre baja a las piernas, vuelve menos al corazón y los reflejos aceleran el pulso.'],[(0,''),(1,''),(2,''),(22,'')],-1,5),
 sabe=T(['William Harvey, 1628: calculó cuánta sangre sale por hora y vio que pesaba más que la persona. Tenía que volver: circula.','Hoy la forma se mide con resonancia. Esta anatomía viene de BodyParts3D.'])))
P.append(paso('Llega del pulmón',0,'¿Cuántas venas traen la sangre del pulmón?','Lo habitual son cuatro: dos de cada pulmón, todas a la aurícula izquierda.',[2.0,-1.5,45.8,30,72,14],[1952],VP,[1945,1953,2140]+AO,modo=0,valv=1,rutas=[(0,Rvp)],corte=None,
 eti=[et('Venas pulmonares izquierdas',(5.6,-1.6,45.4)),et('Venas pulmonares derechas',(-2.8,-.6,46.0)),et('Aurícula izquierda',(1.6,-2.8,46)),],
 donde=T(['La aurícula izquierda es la cámara de más atrás. Queda pegada al esófago.','Viene de: capilares del pulmón. Va a: válvula mitral.']),
 fun=T(['Aquí la sangre llega sin parar y a baja presión. La aurícula la guarda mientras la mitral está cerrada.'],[(6,'4 a 12'),(15,'4 a 12'),(10,'')],0),
 falla=T(['Si la mitral no cierra del todo, parte de la sangre vuelve a la aurícula. La presión sube hacia atrás, hasta el pulmón.'],[(6,''),(15,''),(1,''),(3,'')],0,2),
 sabe=T(['Con un catéter fino con un globo en la punta, que se deja llevar por la sangre (Swan y Ganz, 1970). Encajado en el pulmón, lee casi la presión de esta aurícula.'])))
P.append(paso('La puerta mitral',0,'¿Qué abre la mitral: un músculo o la presión?','La presión. Se abre cuando la aurícula empuja más que el ventrículo. El papilar solo sujeta las cuerdas.',[3.7,1.6,43.3,17,-39,25],PA,VP,AO+PUL,corte=f(CI),modo=2,valv=1,rutas=[(0,Rvp)],
 eti=[et('Valva anterior',(2.1,.5,44.3),1),et('Valva posterior',(3.3,-1.0,43.4),1),et('Cuerdas',(3.9,.9,42.6),1),et('Papilar posteromedial',(4.4,2.9,41.0),1),et('Papilar anterolateral',(6.3,2.5,42.2),1),et('Aurícula izquierda',(1.5,-1.4,46.4))],
 donde=T(['Dos valvas colgadas de un anillo, entre la aurícula y el ventrículo izquierdos.','La anterior es más larga; la posterior abraza más anillo. De su borde salen las cuerdas hacia los dos papilares.']),
 fun=T(['Mira la hoja y la curva a la vez: se abre cuando la línea de la aurícula pasa por encima de la del ventrículo.'],[(6,'4 a 12'),(4,''),(10,'0 a 100'),(8,'')],3),
 falla=T(['La valva deja una rendija. En cada latido una parte se va hacia atrás en vez de salir por la aorta.'],[(2,''),(1,''),(6,''),(15,'')],3,2),
 sabe=T(['Con ultrasonido: el eco de la sangre cambia de tono según su velocidad y dice cuánto pasa y hacia dónde.','Aquí la apertura se calcula con la diferencia de presión (Mynard, 2012). El largo de las hojas es aproximado.'])))
P.append(paso('El ventrículo aprieta',0,'Al empezar a apretar, ¿baja enseguida el volumen?','No. Unos 50 milisegundos están las dos puertas cerradas: sube la presión y el volumen no cambia.',[4.2,2.4,43.6,19,-39,25],PA,VP+COR,AO+PUL,corte=f(CI),modo=2,valv=1,
 eti=[et('Pared izquierda',(7.0,3.4,43.0),1),et('Tabique',(3.6,4.6,43.2),1),et('Cavidad',(4.2,2.2,43.4),1),et('Punta',(7.0,5.9,41.0),1)],
 donde=T(['La pared izquierda es unas tres veces más gruesa que la derecha: empuja contra una presión mucho mayor.']),
 fun=T(['La pared se acorta y engorda. Primero sube la presión; cuando supera a la aorta, sale la sangre.'],[(4,'hasta 120'),(7,''),(2,'60 a 100'),(3,'52 a 72')],1),
 falla=T(['Sin riego, un trozo de pared deja de apretar y se estira cuando los demás empujan. Se ve morado.'],[(2,''),(3,''),(1,''),(15,'')],1,0),
 sabe=T(['Un catéter de conductancia mide presión y volumen en el mismo latido (Baan, 1984).','El volumen también se mide con resonancia, corte a corte.'])))
P.append(paso('La puerta aórtica',0,'¿Por qué esta válvula no tiene cuerdas?','Porque la propia sangre la cierra: al volver llena los tres bolsillos y los aprieta entre sí.',[2.2,2.0,46.2,15,-22,-28],PA,(),PUL+CAV,corte=f(C3),modo=0,valv=1,rutas=[(0,Rao)],
 eti=[et('Válvula aórtica',C['aortica'],1),et('Válvula mitral',C['mitral'],1),et('Pared del ventrículo',(6.6,4.4,42.6),1)],
 donde=T(['Tres bolsillos en la salida del ventrículo. Justo encima nacen las dos coronarias.','Viene de: ventrículo izquierdo. Va a: aorta ascendente.']),
 fun=T(['Se abre cuando el ventrículo supera a la aorta y se cierra cuando deja de hacerlo.'],[(4,''),(5,'menos de 120/80'),(11,'0 a 100'),(9,'')],0),
 falla=T(['La puerta se endurece y abre poco. El ventrículo tiene que apretar mucho más para sacar lo mismo.'],[(4,''),(0,''),(1,''),(3,'')],0,1),
 sabe=T(['Con catéter se comparan las dos presiones a cada lado. Con la diferencia y el flujo se saca el área que abre (Gorlin, 1951).'])))
P.append(paso('Se reparte',0,'¿Llega el pulso al pie a la vez que al cuello?','No. La onda viaja por la pared de la arteria y al pie llega más tarde.',[0,0,8,300,-90,2],(),(),PA,ART,modo=2,
 eti=[et('Cuello',(-3.4,1.0,62)),et('Aorta',(1.6,-1.2,33)),et('Pie',(-9.5,2,-82))],
 donde=T(['De la aorta salen ramas para todo. Cada tramo de este árbol tiene su grosor, su largo y su presión calculada.','Toca una arteria para saber de dónde viene y a quién alimenta.']),
 fun=T(['Más naranja, más presión. Los glóbulos van a la velocidad calculada en cada arteria.'],[(0,'menos de 120/80'),(1,'4 a 8'),(21,'unos 250')],5),
 falla=T(['Entran 200 ml de agua: se llena más el corazón, sale más sangre y sube la presión.'],[(0,''),(1,''),(12,''),(15,'')],5,3),
 sabe=T(['La presión se mide con manguito: se aprieta el brazo y se escucha cuándo vuelve a pasar la sangre (Riva-Rocci, 1896; Korotkov, 1905).'])))
P.append(paso('Vuelve por las venas',1,'¿Qué empuja la sangre de vuelta, si aquí casi no hay presión?','Una diferencia de pocos milímetros de mercurio, más el músculo de las piernas y la respiración.',[-.9,2.8,45.6,26,-60,8],[1953,1945],CAV,[1952]+AO+PUL,corte=f(CD),modo=0,valv=1,rutas=[(1,Rve),(1,Rvi)],
 eti=[et('Vena cava superior',(-1.5,1.6,50.8)),et('Vena cava inferior',(-1.5,1.6,39.0)),et('Aurícula derecha',(-2.6,1.8,45.6)),et('Válvula tricúspide',C['tricuspide'],1)],
 donde=T(['Las dos cavas entran en la aurícula derecha: una desde arriba y otra desde abajo.','La tricúspide tiene tres valvas y es la válvula más ancha.']),
 fun=T(['La sangre se junta en la aurícula y pasa cuando la tricúspide abre.'],[(12,'2 a 6'),(13,''),(24,'0 a 100')],2),
 falla=T(['Con 200 ml más de agua sube la presión de llegada. Si el corazón no puede con ella, se acumula en piernas e hígado.'],[(12,''),(1,''),(15,'')],2,3),
 sabe=T(['Werner Forssmann se metió un catéter por el brazo hasta el corazón en 1929 y se hizo la radiografía. Cournand y Richards lo convirtieron en medida.'])))
P.append(paso('Hacia el pulmón',1,'¿Mueve menos sangre el lado derecho?','No, mueve la misma. Solo trabaja a una presión unas cinco veces menor.',[2.0,4.0,45.6,24,-60,10],[1945,1953],[2140,1183,1236],[1952]+AO+CAV,corte=f(CD),modo=0,valv=1,rutas=[(1,Rpi),(1,Rpd)],
 eti=[et('Ventrículo derecho',(2.6,5.0,42.4),1),et('Válvula pulmonar',C['pulmonar'],1),et('Tronco pulmonar',(2.7,3.8,49.4)),et('A pulmón derecho',(-1.6,-.3,47.9)),et('A pulmón izquierdo',(5.0,-.4,48.2))],
 donde=T(['El ventrículo derecho envuelve al izquierdo por delante. Su pared mide unos 3 mm.','El tronco pulmonar pasa por delante de la aorta y se parte en dos.']),
 fun=T(['El pulmón es un camino corto y ancho: pasa todo el flujo con poca presión.'],[(14,'15 a 30 / 4 a 12'),(25,'0 a 100'),(1,'4 a 8')],2),
 falla=T(['Si el lado izquierdo se queda atrás por un infarto, la sangre se acumula aquí y se filtra líquido al pulmón.'],[(15,''),(14,''),(1,'')],2,0),
 sabe=T(['Presión media normal en reposo: 14 mmHg, reunida de más de mil personas sanas medidas con catéter (Kovacs, 2009).'])))
P.append(paso('La orden eléctrica',0,'¿Se enciende todo el ventrículo a la vez?','No. La onda baja por el tabique y sube por las paredes. Tarda menos de una décima de segundo.',[3.0,2.8,44.2,24,-62,8],PA,COR,AO+PUL+CAV,modo=1,
 eti=[et('Nodo sinusal, aquí empieza',(-2.4,2.4,48.6)),et('Aurículas',(-3.0,3.4,45.2)),et('Ventrículos',(5.6,6.6,42.4),1)],
 donde=T(['El nodo sinusal está arriba de la aurícula derecha, junto a la vena cava superior. El sistema de conducción no está dibujado: se ve su efecto.']),
 fun=T(['Amarillo: por dónde pasa la onda ahora. Detrás queda el músculo contrayéndose.'],[(23,'60 a 80'),(22,'60 a 100')],0),
 falla=T(['La orden nace en la punta del ventrículo derecho, como con un marcapasos. Recorre el músculo por el camino lento y aprieta peor.'],[(23,''),(2,''),(0,'')],0,6),
 sabe=T(['Einthoven registró la señal desde la piel en 1903. Durrer puso cientos de electrodos en corazones humanos y dibujó el mapa de la onda (1970).'])))
P.append(paso('Su propio riego',0,'¿Cuándo recibe sangre el músculo izquierdo?','Sobre todo mientras descansa. Al apretar, aplasta sus propios vasos.',[4.6,4.4,43.8,22,-68,10],PA,COR+VEC,AO+PUL+CAV,modo=1,
 eti=[et('Coronaria izquierda',(2.9,2.6,47.7)),et('Interventricular anterior',(5.2,6.4,43.6),1),et('Circunfleja',(6.9,.9,43.4),1),et('Coronaria derecha',(.2,6.0,44.8),1)],
 donde=T(['Dos arterias nacen en la raíz de la aorta y corren por fuera del músculo. Sus ramas entran hacia dentro.']),
 fun=T(['Es poca sangre para tanto trabajo, por eso el músculo ya le saca casi todo el oxígeno en reposo.'],[(21,'unos 250'),(26,''),(20,'')],0),
 falla=T(['Se tapa la interventricular anterior. Lo que queda después del tapón se apaga y su zona deja de apretar.'],[(21,''),(3,''),(0,''),(15,'')],1,0),
 sabe=T(['Mason Sones inyectó contraste en una coronaria en 1958 y la vio en rayos X.','Reimer (1977) mostró en perros que la muerte del músculo avanza de dentro hacia fuera con las horas: por eso urge abrirla.'])))
O=[0,0,20]
P.append(paso('La célula',2,'¿Cómo se pasan la orden de una célula a otra?','Por el disco intercalar, la unión escalonada: tiene canales que dejan pasar corriente.',O+[21,-128,24],mundo=1,vuela=[7.1,4.4,43.2],
 eti=[et('Núcleo',(0,.12,20.35)),et('Disco intercalar',(6.05,.9,20.3)),et('Miofibrillas y mitocondrias',(-1.6,.6,20.0)),et('Capilar',(3.2,1.85,19.3)),et('Glóbulo rojo',(-3.0,1.8,19.45)),et('Célula vecina',(-10.5,.5,20.6))],
 donde=T(['Mide unos 120 por 25 micras. Está enchufada por los extremos a sus vecinas y casi cada una tiene un capilar al lado.','Tamaño: 1 micra = 1 milímetro.']),
 fun=T(['Se acorta con el mismo latido que has visto en la pared. La mitad o más es maquinaria de contracción y cerca de un tercio, mitocondrias.'],[(19,'1,6 a 2,2'),(16,'0,1 a 1'),(20,'')],4),
 falla=T(['Sin riego se queda sin oxígeno. En segundos aprieta menos; pasados unos 20 minutos empieza a morir.'],[(21,''),(3,''),(20,'')],4,0),
 sabe=T(['Con microscopio electrónico desde los años cincuenta. Con células sueltas y vivas se mide cuánto se acortan.','Las medidas son publicadas; el sitio exacto de cada pieza es un ejemplo.'])))
P.append(paso('Por dentro',2,'¿Cómo llega la orden al centro de la célula?','Por los túbulos T: la membrana se mete hacia dentro en cada línea Z.',[0,0,20,15,118-180,30],mundo=2,vuela=O,
 eti=[et('Membrana',(-3.4,.5,23.6)),et('Túbulo T',(-1.07,2.6,22.0)),et('Mitocondria, abierta: crestas',(2.3,.8,21.45)),et('Miofibrilla',(4.2,-1.4,19.6)),et('Retículo: guarda calcio',(-3.0,4.7,20.6)),et('Línea Z',(-3.2,4.6,18.6))],
 donde=T(['Rojo: miofibrillas. Naranja: mitocondrias. Azul: túbulos T. Verde: retículo. Amarillo: por donde suelta el calcio.','Tamaño: 1 micra = 1 centímetro.']),
 fun=T(['La orden entra por el túbulo T. El retículo suelta calcio, que se ilumina, y las miofibrillas tiran. Luego una bomba lo recoge.'],[(16,'0,1 a 1'),(17,''),(18,''),(26,'')],4),
 falla=T(['El calcio entra durante menos tiempo. Se suelta menos y la fuerza cae.'],[(16,''),(18,''),(3,'')],4,7),
 sabe=T(['El calcio se ve con proteínas que brillan al tocarlo: aecuorina, sacada de una medusa (Allen y Blinks, 1978).','Los túbulos y la hendidura se ven con microscopio electrónico.'])))
P.append(paso('El filamento que tira',2,'Cuando el músculo se acorta, ¿se encogen los filamentos?','No. Miden lo mismo: se deslizan unos entre otros.',[0,0,20,9.5,-62,16],mundo=3,vuela=[0,0,20],
 eti=[et('Filamento grueso: miosina',(1.5,.35,20.35)),et('Filamento fino: actina',(3.4,.3,20.3)),et('Cabezas de miosina',(-1.9,.4,20.3)),et('Troponina',(-3.5,.35,20.25)),et('Titina',(4.55,0,20.4)),et('Línea Z',(5.0,0,20.7))],
 donde=T(['Un trocito de una miofibrilla, de una línea Z a la siguiente. Largo y grosor están a la misma escala: 1 micra = 5 centímetros.']),
 fun=T(['El calcio se pega a la troponina (amarillo) y deja libre la actina. La cabeza se engancha (naranja), tira y se suelta gastando ATP.'],[(16,'0,1 a 1'),(17,''),(18,''),(19,'1,6 a 2,2')],4),
 falla=T(['Con menos calcio se ocupan menos troponinas y se enganchan menos cabezas. El ventrículo expulsa menos.'],[(17,''),(18,''),(2,''),(3,'')],4,7),
 sabe=T(['Dos grupos lo vieron en 1954: la banda A no cambia de largo y la I sí (A. Huxley y Niedergerke; H. Huxley y Hanson).','Con rayos X se mide la separación entre filamentos.'])))
Q=dict(pasos=P,nom=J['nom'],sis=[J['tej'][i] for i in range(N)],cen=[round(x,2) for c in cen for x in c],tam=[round(x,2) for c in J['tam'] for x in c],
 pal=[['corazon pecho',0],['pulmonar pulmon auricula',1],['mitral valva cuerdas papilar',2],['ventriculo presion volumen sistole fraccion',3],['aortica valvula',4],['arterias pulso reparto',5],['cava venas tricuspide',6],['pulmonar derecho',7],['electrico impulso nodo ritmo marcapasos',8],['infarto coronaria coagulo',9],['celula miocito capilar',10],['mitocondria calcio reticulo tubulo',11],['sarcomero actina miosina troponina filamento',12]])
json.dump(Q,open(G+'Content/Datos/estudio.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print(len(P),'pasos',os.path.getsize(G+'Content/Datos/estudio.json'))
for i,p in enumerate(P):
    for k in ('sol','ent','gho','san'): assert all(0<=x<N for x in p[k]),(i,k)
