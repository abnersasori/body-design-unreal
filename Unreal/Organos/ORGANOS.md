# Órganos de Body Design

Qué hay hoy, qué le falta y de dónde saldría. Todo lo medido sale de las mallas de
`Fuente/*.glb` con los guiones de `Organos/guiones/`, no de mirar a ojo.
Nada de `Fuente/` ni de `Content/` se ha modificado.

## 1. Qué órganos hay y cómo están

Volumen = el que encierra la propia malla. "Cerrada" quiere decir que no tiene bordes
sueltos, así que se puede cortar con un plano y rellenar el corte.
tri/cm² = triángulos por centímetro cuadrado de superficie; por debajo de 3 se ven las caras planas.

| Órgano | Piezas | Volumen | Triángulos | Cerrada | Qué le falta |
|---|---|---|---|---|---|
| **Corazón** | 19 grupos | ver §2 | 52 000 | sí | sin sistema de conducción ni trabéculas; versión llena en §3b, aún fuera de la app |
| Hígado | 9 segmentos | 1 914 cm³ | 23 312 | sí | **está dentro de `vena.glb`, no de `viscera.glb`**; sin cápsula ni vesícula unida |
| Pulmones | 5 lóbulos | 2 976 cm³ | 55 716 | sí | lóbulos reconstruidos, sin fisuras reales ni alvéolos; 11 tri/cm² |
| Tráquea y bronquios | 101 | 124 cm³ | 33 304 | sí | el árbol se corta en el bronquio segmentario |
| Cerebro, circunvoluciones | 32 | 561 cm³ | 17 498 | sí | sin corteza continua: son bloques sueltos por giro |
| Cerebro, sustancia blanca | 2 | 345 cm³ | 10 036 | sí | sin haces de fibras |
| Cerebelo y tronco | 10 | 162 cm³ | 22 862 | sí | — |
| Ventrículos del cerebro | 5 | 31 cm³ | 9 120 | sí | — |
| Riñón izquierdo | 1 | 103 cm³ | 1 274 | sí | **hueco: sin corteza, médula, pirámides ni pelvis**; 5,0 tri/cm² |
| Riñón derecho | 1 | 106 cm³ | 988 | sí | lo mismo |
| Bazo | 1 | 111 cm³ | 568 | sí | hueco; 1,7 tri/cm², se le ven las caras |
| Estómago | 1 | 559 cm³ | 774 | sí | hueco, sin capas ni pliegues; 0,9 tri/cm², el peor de todos |
| Intestino delgado | 54 trozos | 742 cm³ | 6 222 | sí | tubos sueltos, sin luz ni mesenterio unido; 2,5 tri/cm² |
| Intestino grueso | 7 | 1 148 cm³ | 7 604 | sí | hueco |
| Páncreas | 2 | 129 cm³ | 3 916 | sí | conducto aparte, no unido |
| Vesícula | 1 | 17 cm³ | 1 024 | sí | — |
| Vejiga | 1 | 74 cm³ | 96 | sí | 96 triángulos: prácticamente una bolsa lisa |
| Suprarrenales | 2 | 15 cm³ | 2 688 | sí | — |
| Tiroides y timo | 12 | 26 cm³ | 13 544 | sí | — |

**De dónde saldría lo que falta** (nada descargado todavía; cada archivo lo aprueba el usuario):

| Qué | Fuente | Licencia |
|---|---|---|
| estómago, bazo, intestino, músculos grandes, mejor malla | [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) | CC BY-SA 4.0 (obliga a compartir igual) |
| riñón, bazo, estómago a escala real | [Human Reference Atlas, HuBMAP](https://hubmapconsortium.github.io/ccf/pages/ccf-3d-reference-library.html) | CC BY 4.0 |
| piezas sueltas de tomografía | [NIH 3D](https://3d.nih.gov/collections/40) | según el modelo |
| el mismo cuerpo con malla más fina | [BodyParts3D](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html) | CC BY 4.0, ya en uso |

## 2. El corazón del atlas: medido contra lo publicado

Esto es el atlas tal como venía. La versión corregida está en §3b.

Medido en `Organos/guiones/`: `saca.py` separa las piezas, `mide_pared.py` mide los grosores
con rayos desde el centro de cada cavidad, `diam.py` mide los tubos por el área de su corte,
`mide_cuerdas.py` cuenta las cuerdas rebanando la válvula.

| Magnitud | En el modelo | Publicado | Fuente | ¿Cuadra? |
|---|---|---|---|---|
| Pared libre del ventrículo izquierdo | base 9,6 · medio 9,5 · punta 10,3 mm | hombres: base 7,5–9,0 · medio 6,6 ± 1,2 · punta 6,1–6,8 mm | Kawel-Boehm 2020, tabla 26 | **no: gruesa**, sobre todo en el medio y la punta |
| Tabique | base 8,1 · medio 9,9 · punta 9,1 mm | medio 7,4 ± 1,3 y 7,9 ± 1,2 mm | igual | base **sí**; medio **grueso** |
| Pared libre del ventrículo derecho | 3,2–3,3 mm | 3 ± 1 mm | Maceira 2023 | **sí** |
| Músculo de los dos ventrículos | 161 cm³ → 169 g con densidad 1,05 | 121 ± 28 (izquierdo) + 66 ± 15 (derecho) = 187 g | ídem, tablas 2 y 9 | **sí** |
| Cavidad del ventrículo izquierdo | 97 mL | 155 ± 30 mL (95–215) | Kawel-Boehm 2020, tabla 2 | **no: se queda corta** |
| Cavidad del ventrículo derecho | 116 mL | 166 ± 39 mL (87–244) | ídem, tabla 10 | **no: corta** |
| Aurícula izquierda | 51 mL | mínimo 32 ± 9 mL (14–50) | ídem, tabla 14 | **no: grande** para un corazón lleno |
| Aurícula derecha | 84 mL | mínimo 50 ± 17 mL (16–84) | ídem, tabla 17 | en el tope |
| Aorta ascendente, diámetro | 23,5 mm | 27 ± 4 mm (19–34) | ídem, tabla 39 (Davis 2014) | **sí**, dentro del rango |
| Tronco pulmonar, diámetro | 27,4 mm | 22,9 ± 2,4 lleno; 27,4 al expulsar | Burman 2016 | **ancho** para un corazón lleno |
| Largo del ventrículo, punta a base | 87 mm la cavidad; 85 de la punta por fuera al anillo | 99 ± 14 mm, medido por fuera | Støylen 2016 | corto, dentro del rango |
| Cuerdas de la mitral | **rehechas**: 27, con 118 puntas | 25 (15–32) | Lam 1970, en Ross 2020 y Chen 2020 | **sí** |
| Grosor de las ramas del borde | **rehechas**: 0,50 mm | 0,57 ± 0,11 mm | Zuo 2016, medido | **sí** |

**Por qué las cavidades salen cortas: no se sabe.** Una versión anterior de esta hoja decía que
el modelo venía de un cuerpo fijado; era falso. BodyParts3D parte de la resonancia de un
[varón vivo](https://pmc.ncbi.nlm.nih.gov/articles/PMC2686534/), con piezas añadidas a mano, y no
dice en qué momento del latido. Pared gruesa y cavidad pequeña a la vez encajaría con un corazón a
medio contraer, pero es una suposición. La pared izquierda mide 9 mm en todas partes, punta incluida:
un corazón real no es tan parejo, aunque 9 mm sí es un grosor posible (ver `CORAZONES_REALES.md`).

**Corregido aquí:** antes esta hoja llamaba "cortas" a las aurículas por compararlas con su volumen
máximo. Con los ventrículos llenos toca compararlas con el mínimo.

**Lo que sí está por dentro.** Cuatro cavidades aparte y cerradas; cuatro válvulas con sus valvas
sueltas (mitral 2, tricúspide 3, aórtica 3, pulmonar 3); cinco músculos papilares; coronarias
(59 ramas), venas cardíacas (28) y seno coronario. Uno de los papilares izquierdos estaba mal
puesto: ver §3.

**Se puede cortar.** Las 19 piezas del corazón están cerradas, sin bordes sueltos, así que
un plano las corta limpio y el corte se puede rellenar. El plano de cuatro cámaras no se
elige a ojo: el eje largo sale de la forma del propio ventrículo izquierdo y el plano es el
que contiene ese eje y el centro del ventrículo derecho (`corta.py:ejes`).

## 3. Válvulas mitral y tricúspide, rehechas

En `malla/valvas/`. Fotos: `fotos/valvulas_mitral.png`, `valvulas_tricuspide.png`, `valvulas_corte.png`.
**Todavía no están en la app.**

| | En el atlas | Ahora | Publicado |
|---|---|---|---|
| Cuerdas mitrales | unas 20, fundidas entre sí | 27: 12 por papilar y 3 de la pared | 12 por papilar (Çandır 2025) |
| Cuerdas tricúspides | fundidas entre sí | 25: 7 anterior, 6 posterior, 9 septal, 3 comisurales | lo mismo (Silver 1971) |
| Puntas en las valvas | sin contar | 118 y 75 | ~106 (Mundra 2018) y 73 ± 13 (Skwarek 2007) |
| Tronco | 1,47 mm | mitral 0,65–1,27; tricúspide 0,8–1,2 mm | Lam 1970, Zuo 2016, Kocak 2004 |
| Largo, mitral anterior | sin medir | 15–24 mm, siguiendo la cuerda | 17–19 mm (Barry 2023) |
| Largo, mitral posterior | sin medir | 20–31 mm | 13–15 mm (Barry 2023): **largas** |
| Largo, tricúspide anterior | sin medir | 24–40 mm | 12,6 mm, 7–19 (Bansode 2025): **largas** |
| Alto valva mitral anterior | 14 mm | 23 mm | 21–26 mm |

**Correcciones al atlas**
- El papilar posteromedial estaba sobre el tabique. Se giró 85° hasta la pared inferior, donde lo
  ponen 143 de 148 tomografías (Van Laethem 2025).
- Cada papilar izquierdo va ahora a la mitad de las **dos** valvas; en el atlas, cada uno a una sola.
- Las dos valvas mitrales eran bajas y se alargaron.

**Lo que no está publicado y se decidió aquí:** el sitio exacto de cada cuerda (repartidas parejas
a lo largo del borde), el número de basales y la curva de cada una.

**Lo que sigue mal**
- Los papilares derechos quedan lejos de la válvula, por eso esas cuerdas salen largas. Se buscó un
  sitio más alto en su misma pared (`busca_vd.py`) y no cabe; subirlos los llevaba al tabique, así que
  se dejaron como en el atlas.
- La valva posterior mitral queda alta respecto a los papilares; mismo efecto, menor.
- Las valvas son algo gruesas: 1,5–1,8 mm contra 0,6–1 mm.

**Revisión independiente** (otro código, midiendo las mallas): 27 y 25 cuerdas, 118 y 75 puntas, todas
clavadas en su valva y en su músculo, tubos cerrados y sin huecos en las ramas. La primera pasada encontró
una cuerda metida 2 mm en una valva, otra sin clavar y 23 pares de cuerdas solapadas; se corrigió y se
volvió a medir con ese mismo código. Quedan roces de menos de 0,5 mm entre vecinas, casi todos donde se juntan en las comisuras,
y uno de 0,45 mm de A6 contra su propio papilar.

## 3b. El corazón lleno

En `malla/lleno/`: el instante en que los ventrículos acaban de llenarse. **No está en la app.**
Se empuja desde dentro de cada cavidad como un líquido que no se comprime: el músculo se estira y
adelgaza sin perder volumen, y válvulas, coronarias y vasos viajan con él.

| | Atlas | Lleno | Publicado (hombres) |
|---|---|---|---|
| Ventrículo izquierdo | 97 mL | 151 | 147 ± 33 de sangre |
| Ventrículo derecho | 116 mL | 167 | 163 ± 27 |
| Aurícula izquierda | 51 mL | 34 | 32 ± 9 |
| Aurícula derecha | 84 mL | 54 | 50 ± 17 |
| Pared libre izquierda, base · medio · punta | 9 mm en todas | 7,6 · 7,4 · 7,2 | 7,5–7,9 · 6,5–7,0 · 6,1–6,8 |
| Tabique, base · medio · punta | 7,8 · 9,4 · 9,0 | 6,4 · 7,4 · 6,6 | 8,8–9,0 · 7,4–7,9 · 6,1–6,8 |
| Pared libre derecha | 3,2 mm | 2,6 | 3 ± 1 |
| Diámetro del ventrículo izquierdo | 47,5 mm | 54,9 | 53 ± 5 |
| Punta por fuera a anillo mitral | 85 mm | 93 | 99 ± 14 |
| Músculo de los ventrículos | 169 g | 170 | — |

Los ventrículos llevan unos 5 mL de más porque en el modelo los papilares van dentro de la cavidad.

**Lo que se decidió aquí, sin medida publicada:** cuánto crece cada zona (se probaron cuatro repartos
y quedó el que mejor cuadra) y cuánto sube la punta de cada papilar derecho.

**Lo que sigue mal:** el tabique queda fino en la base; el ápex mide 6,6 mm y en un corazón real baja a
1–2 mm; el corazón ocupa unos 57 mL más y los órganos vecinos no se han movido.

Las paredes de las aurículas perdieron un 5 % de volumen, y los extremos de las venas pulmonares izquierdas
se movieron hasta 2,8 mm: al meterlo en el cuerpo habrá que empalmarlos (aorta y cavas, 0,3 mm).

**Revisión independiente** (otro código): encontró los papilares engordados entre un 9 y un 24 %, un pico de
1,1 mm de la cavidad izquierda dentro del músculo y pliegues en la pared derecha. Corregido con `repasa.py` y
medido otra vez con ese mismo código: papilares con el volumen del atlas, sangre libre 146 y 162 mL, piezas
sin cruces nuevos consigo mismas, 118 y 75 puntas en su valva y 52 cuerdas con su nacimiento clavado. Quedan
9 cuerdas de la tricúspide que rozan la pared, hasta 0,65 mm (en el atlas eran 6, hasta 1,0). El largo de cada
cuerda cambia hasta un 21 % respecto a §3, porque se tejieron de nuevo; la media casi no.

## 4. Lo que falta por hacer, por orden

1. **Pared izquierda del corazón lleno:** engrosar el tabique en la base y afinar el extremo de la punta
   (`CORAZONES_REALES.md`).
2. **Sistema de conducción.** Faltan el nódulo sinusal, el nodo, el haz y las fibras.
3. **Trabéculas y banda moderadora** del ventrículo derecho.
4. Después, uno por uno: **pulmón**, **riñón** (el más hueco de los grandes), **hígado**, **cerebro**.

## 5. Guiones

| Archivo | Qué hace |
|---|---|
| `guiones/mallas.py` | lee los `.glb`, separa las piezas, mide volumen, área y bordes sueltos |
| `guiones/saca.py` | saca las 19 piezas del corazón a `malla/*.obj` en centímetros |
| `guiones/corta.py` | calcula el eje del corazón y corta cualquier pieza con un plano |
| `guiones/relleno.py` | dibuja los cortes rellenos y mide el grosor con rayos |
| `guiones/mide_pared.py` | separa pared izquierda, derecha y tabique |
| `guiones/diam.py` | diámetro de un tubo por el área de su corte |
| `guiones/mide_cuerdas.py` | cuenta y mide las cuerdas rebanando la válvula |
| `guiones/pinta3d.py` | dibujante 3D con profundidad por píxel; corta la malla con un plano |
| `guiones/vistas.py` | saca las seis vistas de `fotos/` |
| `guiones/separa.py`, `valvas.py`, `alisa_bl.py` | quitan a cada valva las cuerdas fundidas del atlas y la cierran y alisan |
| `guiones/alarga.py` | alarga las dos valvas mitrales hasta el alto publicado |
| `guiones/papilar_pm.py` | recoloca el papilar posteromedial |
| `guiones/busca_vd.py` | busca sitio para los papilares derechos en su misma pared (no lo hay) |
| `guiones/receta.py` | cuántas cuerdas, de dónde a dónde y de qué grosor, con la fuente de cada número |
| `guiones/teje.py`, `rejilla.py`, `guia.py` | construyen las cuerdas ramificadas y las hacen esquivar lo que tocan |
| `guiones/revisa_cuerdas.py` | cuenta, mide y busca cuerdas que atraviesen algo |
| `guiones/mide_corazon.py`, `anillos.py` | miden volúmenes, paredes, anillos y papilares (`malla` o `malla/lleno`) |
| `guiones/infla.py`, `llena_corazon.py` | llenan el corazón y rehacen todas sus piezas (unos 10 min) |
| `guiones/repasa.py`, `cruces.py` | quitan pliegues y picos, devuelven el volumen a los papilares y buscan cruces |
| `guiones/foto_bl.py`, `fotos_valvulas.py` | fotos de las válvulas con Blender oculto |

Todo corre oculto y mudo, sin abrir ninguna ventana.

## 6. Fuentes

- Kawel-Boehm N. et al., *Reference ranges ("normal values") for cardiovascular magnetic resonance in adults and children*, J Cardiovasc Magn Reson 2020;22:87 — https://pmc.ncbi.nlm.nih.gov/articles/PMC7734766/ (hay una corrección de 2021 sin consultar: https://pmc.ncbi.nlm.nih.gov/articles/PMC8521940/)
- Kawel-Boehm 2025, 6 213 hombres: volúmenes — https://pmc.ncbi.nlm.nih.gov/articles/PMC12159681/
- Støylen 2016: largo y diámetro del ventrículo izquierdo — https://pmc.ncbi.nlm.nih.gov/articles/PMC5051511/
- Maceira 2023: pared del ventrículo derecho — https://pmc.ncbi.nlm.nih.gov/articles/PMC9909951/
- Burman 2016: diámetro del tronco pulmonar
- Çandır 2025, 89 corazones sanos: cuerdas por papilar y valva — https://journals.viamedica.pl/folia_morphologica/article/download/99585/77956
- Barry 2023, 31 corazones: número y largo de las cuerdas mitrales — https://cardiothoracicsurgery.biomedcentral.com/articles/10.1186/s13019-023-02232-2
- Mundra 2018, 98 corazones: cuerdas por papilar e inserciones — https://jamdsr.com/uploadfiles/14ChordaeTendinaeofMitralValvevol6issue2pp66-70.20190308054818.pdf
- Zuo 2016: grosor de las cuerdas mitrales — https://pmc.ncbi.nlm.nih.gov/articles/PMC5058331
- Gunnal 2015, 116 corazones: 22,6 inserciones por valva, contando ramas — https://pmc.ncbi.nlm.nih.gov/articles/PMC4379635
- Karagodin 2020: sitio de los papilares y a qué valvas van — https://pmc.ncbi.nlm.nih.gov/articles/PMC7461701
- Van Laethem 2025: papilares por segmento en tomografía — https://pmc.ncbi.nlm.nih.gov/articles/PMC12471129
- Topilsky 2013: separación entre papilares — https://pmc.ncbi.nlm.nih.gov/articles/PMC3698758
- Silver 1971 (tricúspide, 50 válvulas): el total de 25 está confirmado en otra revisión; el reparto 7/6/9/3 solo se leyó en el resumen — https://www.ahajournals.org/doi/pdf/10.1161/01.cir.43.3.333
- Kocak 2004, 200 corazones: grosor de las cuerdas de la tricúspide — https://smj.org.sa/content/25/8/1051.full.pdf
- Khan, Ali y Karim, 25 corazones: el 44 % nace de pared o tabique — Pakistan Heart Journal
- Skwarek 2007: terminaciones y ramas de la tricúspide — https://journals.viamedica.pl/folia_morphologica/article/download/16012/12650
- Lam 1970: grosores de los troncos mitrales, solo de segunda mano (Ambiga y Verma 2025) — https://dergipark.org.tr/en/download/article-file/4403176
- Bansode 2025, 68 corazones: largo de las cuerdas de la tricúspide anterior (IJMEDPH, pp. 2105–2109)
- Ross 2020, revisión — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7148526/ · Chen 2020 — https://eprints.gla.ac.uk/221920/1/221920.pdf
- BodyParts3D (DBCLS), origen de las mallas, CC BY 4.0 — https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html

**No encontrado en ninguna fuente leída:** la altura de los papilares derechos.
