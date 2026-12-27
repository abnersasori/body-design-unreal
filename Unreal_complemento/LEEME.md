# Complemento de Body Design (Unreal)

Preparado el 26 de diciembre de 2026. Acompaña a `Unreal.zip`, que trae el proyecto y la aplicación. Aquí está lo que vivía fuera de esa carpeta.

## 1. Solo quiero usar la aplicación

1. Descomprime `Unreal.zip` en una carpeta de ruta corta, por ejemplo `C:\BodyDesign`.
2. Abre `Unreal\Salida_nueva\Windows\BodyDesign.exe`. Es la versión más reciente (26 dic, 15:23). `Salida`, `Salida_anterior` y `Salida_vieja` son versiones viejas.
3. No separes el `.exe` del resto de su carpeta: no funciona solo.
4. Si Windows dice que falta `VCRUNTIME140.dll` o `MSVCP140.dll`, instala `1_instalador\vc_redist.x64.exe`.

Hace falta Windows de 64 bits y una gráfica con DirectX 12 (Shader Model 6). No hace falta Unreal ni nada más de este complemento.

## 2. Quiero abrir o editar el proyecto

| Requisito | Para qué | Dónde estaba en el equipo original |
|---|---|---|
| Unreal Engine 5.9 | Abrir `Unreal\BodyDesign.uproject` | `@UE_5_9_ROOT@` |
| Visual Studio 2022 Build Tools, MSVC 14.44, y Windows SDK 10.0.22621 | Solo para compilar el C++ | `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools` y `C:\Program Files (x86)\Windows Kits\10` |

- Unreal se instala desde Epic Games Launcher; Visual Studio y el SDK, desde Microsoft. No van aquí.
- El proyecto trae el módulo ya compilado para Unreal 5.9.0. Con otra versión, o si Unreal pide recompilar, hace falta Visual Studio.
- Los modelos que usa Unreal ya están en `Unreal\Content`, y los `.glb` de los que se importaron, en `Unreal\Fuente`.

## 3. Qué trae este complemento

| Carpeta | Contenido | ¿Hace falta para abrir el proyecto? |
|---|---|---|
| `1_instalador` | Instalador de Visual C++ de Microsoft, versión 14.50.35719, copiado de Unreal 5.9 | Solo si falta en el equipo |
| `2_flujo_sangre\cavidad` | Entradas y resultados del cálculo del flujo dentro del ventrículo | No. **Solo para regenerar datos** |
| `3_origen_modelos` | Datos, piezas reconstruidas y guiones de los que salieron los modelos | No. **Solo para regenerar datos** |

## 4. Regenerar datos (opcional)

El resultado final de todo esto ya está dentro de `Unreal`. Haz una copia antes: estos guiones sobrescriben archivos del proyecto.

| Archivo del proyecto | Guion (en `Unreal\Guiones`) | Necesita de este complemento |
|---|---|---|
| `Content\Datos\flujo.bin` | `cavidad\campo.py` | `sano2.bin.rej` e `infarto2.bin.rej` |
| Los dos `.bin.rej` | `cavidad\cav.cpp`, compilado con `comp.bat` | `sano.dat` e `infarto.dat` |
| `Content\Datos\vivo.bin` y cuatro `.glb` de `Fuente` | `vivo_datos.py` | `3_origen_modelos` |

Órdenes:

```
cav.exe sano.dat sano2.bin 2 2
cav.exe infarto.dat infarto2.bin 2 2
python campo.py
python vivo_datos.py "RUTA\Unreal_complemento\3_origen_modelos"
```

`vivo_datos.py` se lanza desde la carpeta `Unreal\Guiones`.

Para los `.dat`, usa los que vienen aquí. `cavidad\datos.py` los creaba a partir de grabaciones de la app, y la grabación original del caso de infarto ya no existe: no se puede rehacer `infarto.dat` idéntico.

### Origen de los modelos

- `3_origen_modelos\cuerpo`: el cuerpo en el formato del primer visor. De ahí `work\tools\exporta.mjs` sacó los `.glb` de `Fuente`.
- `3_origen_modelos\work\bp\rec`: piezas reconstruidas para el proyecto (carótidas, yugulares, vagos, hipoglosos, faciales y pulmones).
- `3_origen_modelos\work\tools` y `work\bp`: guiones. Los `.mjs` piden Node.js, `npm install` y Google Chrome. `cuerpo\index.html` pide además three.js, que no va incluido.

Los atlas públicos descargados no van incluidos, así que con esto no se puede repetir la conversión desde el primer paso. Estaban en `work\bp` y `work\raw` de la carpeta de trabajo (ver el apartado 6). Son BodyParts3D, (c) DBCLS, y Human Reference Atlas, ambos CC BY 4.0. Conserva esa atribución si compartes los modelos.

## 5. Programas de los guiones (opcional)

No van aquí porque son de terceros y se instalan aparte.

| Programa | Lo usa | Ruta original |
|---|---|---|
| Python 3.13 con `numpy`, `pillow`, `onnxruntime`, `tokenizers`, `moderngl` | Guiones en general | `C:\Python313` |
| Python 3.11 con `numpy`, `scipy` | `Grafo\guiones\actualiza.py` | `@USER_HOME@\AppData\Local\Programs\Python\Python311` |
| Modelo `paraphrase-multilingual-MiniLM-L12-v2` (ONNX) | Buscador de `Grafo` | `@USER_HOME@\.cache\huggingface\hub` |
| Blender 4.4 | `Organos\guiones` | `C:\Program Files\Blender Foundation\Blender 4.4` |
| ffmpeg | Grabar videos | `C:\ffmpeg\ffmpeg-2025-10-12-git-0bc54cddb1-essentials_build` |
| Piper y su voz en español | Narración de videos | `@USER_HOME@/piper-es` |

Versiones usadas: en Python 3.13, numpy 2.2.3, pillow 13.0.0, onnxruntime 1.32.0, tokenizers 0.23.3 y moderngl 5.13.0; en Python 3.11, numpy 1.26.4 y scipy 1.15.1.

## 6. Rutas que hay que cambiar

La aplicación y el proyecto de Unreal no dependen de estas rutas. Los guiones sí las llevan escritas y fallan en otro equipo hasta cambiarlas:

| Ruta escrita | Cámbiala por | Dónde aparece |
|---|---|---|
| `@BODY_DESIGN_ROOT@/Unreal` | Tu carpeta `Unreal` | `Guiones` (`.sh` y `.py`), `Organos\guiones`, `Caminar\malla.py`, `work\tools\exporta.mjs` |
| `@BODY_DESIGN_ROOT@/Unreal_complemento/2_flujo_sangre/cavidad/` | `2_flujo_sangre\cavidad` de este complemento | `Guiones\cavidad\campo.py`, línea 5 |
| `@BODY_DESIGN_ROOT@/herramientas` | Bórrala e instala `numpy` y `pillow` en Python | `Guiones\cavidad\*.py`, `Guiones\video\monta.py` y `sonda.py` |
| `@UE_5_9_ROOT@` | Tu carpeta de Unreal 5.9 | `Guiones\compila.sh`, `empaca.sh` y los demás `.sh` que lo lanzan |
| `C:\Program Files\Microsoft Visual Studio\2022\Community` | Tu Visual Studio | `Guiones\cavidad\comp.bat` |
| Rutas de ffmpeg, Blender y Piper del apartado 5 | Las tuyas | `Guiones\video`, `Guiones\tomas_c.json`, `Organos\guiones\valvas.py` |

Carpeta de trabajo original de `3_origen_modelos`:
`@BODY_DESIGN_ROOT@/Unreal_complemento/3_origen_modelos`

## 7. Qué se comprobó

- `flujo.bin`, `vivo.bin` y los cuatro `.glb` que toca `vivo_datos.py` se regeneraron en una copia con los datos de este complemento y salieron idénticos a los del proyecto.
- El paso de `cav.exe` (de los `.dat` a los `.bin.rej`) no se pudo comprobar: se intentó repetir y no terminó en 5 minutos. Los `.bin.rej` incluidos son los originales.
- El instalador de Visual C++ tiene una firma válida de Microsoft. No se ejecutó.
- La aplicación no se abrió, y nada de esto se probó en otro equipo.
