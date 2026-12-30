# Corazones reales publicados: cuál usar

Buscado y comprobado en las páginas oficiales el 27-12-2026. Descargada solo la **1** (58 MB, huella comprobada), en
`externo/king_promedio/`. Citar: Rodero et al. 2021, PLoS Comput Biol, https://doi.org/10.5281/zenodo.4593739 (CC BY 4.0).

| Colección | Qué trae | De quién | Licencia | Mínimo útil |
|---|---|---|---|---|
| **1. [Corazón promedio, King's College](https://zenodo.org/records/4593739)** | 4 cámaras con pared, aorta, pulmonar | promedio de 19 adultos sin cardiopatía (la cohorte: 14 hombres y 6 mujeres, 37–67 años); tomografía, en diástole | CC BY 4.0, libre | 58 MB (`average.tar.gz`) |
| 2. [Los 20 por separado](https://zenodo.org/records/4590294) | lo mismo, persona por persona | no dice cuál es hombre o mujer | CC BY 4.0, libre | 54 MB cada uno |
| **3. [Human Organ Atlas, LADAF-2021-17](https://doi.esrf.fr/10.15151/ESRF-DC-2313101059)** | imagen 3D finísima: se ven papilares, cuerdas y valvas | hombre de 63 años, donado, fijado en alcohol | CC BY 4.0, libre | ~190 MB muy reducido, ~1,5 GB para papilares (estimado) |
| 4. [Hombre sano de 33 años, KIT](https://zenodo.org/records/10526554) | 4 cavidades y superficie externa | una persona, resonancia, casi lleno | CC BY-NC 4.0: **no comercial** | 1,5 MB |
| 5. [271 sanos, solo ventrículos](https://zenodo.org/records/14261122) | forma media y cómo varía | 188 hombres, 123 de ellos deportistas | CC BY 4.0, libre | 3 MB |
| 6. [50 corazones, King's 2026](https://zenodo.org/records/19351401) | 4 cámaras, malla más fina | 13 hombres sanos; no dice la fase | CC BY 4.0, libre | 253 MB |
| 7. [5 hombres sanos](https://zenodo.org/records/19203952) | 4 cámaras | resonancia de cortes gruesos | CC BY 4.0; acceso dudoso | 153 MB |

**Límites de la 1:** solo la pared izquierda está medida; la derecha y las aurículas llevan un grosor fijo
puesto por los autores. Sin papilares, cuerdas ni valvas. La toma es hacia el 71 % del latido, así que
puede faltar el último empujón de la aurícula.

**Límites de la 3:** corazón sin latir y con la aurícula izquierda colapsada: sirve para la forma de papilares,
cuerdas y valvas, no para volúmenes. No trae las piezas separadas; hay que separarlas aquí.

**Descartadas:** corazones enfermos (Zenodo 3890034, HVSMR-2.0), TotalSegmentator (el corazón es una sola
pieza), Cardiac Atlas Project (permiso sin aclarar), ImageCAS (licencia sin confirmar).

## Nuestra pared izquierda contra la del corazón promedio

Medido con dos códigos distintos; coinciden (diferencia de hasta 0,4 mm en las medianas de pared). Grosor en mm.

| | Atlas | Nuestro lleno | Promedio real |
|---|---|---|---|
| Ventrículo izquierdo | 97 mL | 151 mL | 127 mL |
| Pared libre, base · medio · punta | 8,9 · 9,0 · 9,0 | 7,5 · 7,3 · 6,8 | 9,7 · 8,9 · 7,9 |
| Tabique, base · medio · punta | 7,9 · 9,4 · 9,0 | 6,4 · 7,3 · 6,7 | 10,2 · 9,4 · 8,0 |
| Extremo de la punta, mínimo | 8,8 | 6,2 | 3,8 |

**No se copia el grosor.** Ese corazón se tomó al 71 % del latido, antes de llenarse del todo: en las mismas
personas la pared baja de 6,5 a 5,7 mm hasta el final (Chen 2025). Además tiene mucho músculo para su cavidad:
142 g y 127 mL, contra 103 ± 21 g y 166 ± 32 mL en hombres por resonancia (Petersen 2017). Nuestros 7,3 mm son
normales para un hombre (6,3 ± 1,1 Kawel 2012; 6,6 Hindsø 2017; 7,9 ± 1,2 Walpot 2019).

**Sí se copia el reparto.** De la base a la punta va como 1,09 · 1,00 · 0,87. En el nuestro el tabique va al revés:
más fino en la base que en el medio.

**La punta sale de otra fuente.** El promedio borra el punto fino. En corazones sanos mide 1,2 ± 1,1 mm en una zona de
4,4 ± 2,9 mm de ancho (Johnson 2009, 64 personas) y 2 mm o menos en el 97 % de 60 autopsias (Bradfield 1977).

**No usar de este modelo:** ventrículo derecho (3,5 mm) y aurículas (2 mm): los autores fijaron ese grosor.

Casi todos estos estudios se leyeron solo en su resumen. Guiones: `lee_king.py`, `compara_pared.py`, `foto_compara.py`.
