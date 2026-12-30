# Body Design Unreal (`abnersasori/body-design-unreal`)

> **Repositorio Público** · Categoría: [**Mega Proyectos**](https://github.com/abnersasori/mega-proyecto)

Simulador anatómico, cardiovascular y biomecánico humano en tiempo real construido sobre **Unreal Engine 5.9 (C++ / DirectX 12 / Shader Model 6)** acompañado de un solucionador numérico propio en C++/Python para flujo sanguíneo intracavitario ventricular (comparación fisiológica **corazón sano vs. infarto agudo de miocardio**), cinemática y costo metabólico de marcha humana (`Camina.h` / `CaminaPesos.h`), disección multicapa de sistemas anatómicos, laboratorio electrofisiológico (`visor/lab.js`) y buscador semántico offline por grafo anatómico (`ONNX`).


> **Rama hermana ampliada**: Ver también [**Body Design ASTRA (`abnersasori/body-design-astra`)**](https://github.com/abnersasori/body-design-astra) (integración *Todo-en-1* con patología, farmacología molecular, síntesis de proteínas y módulo quirúrgico de Bypass Coronario por grafo de dependencias).

![Atlas anatómico 3D completo en Unreal Engine 5.9](docs/imagenes/01_cuerpo_completo_sistemas.png)

| Hemodinámica Ventricular Sana | Flujo Intracavitario en Infarto | Comparación Anatómica de Corazones | Biomecánica de la Marcha |
|---|---|---|---|
| ![Corazón sano](docs/imagenes/02_hemodinamica_corazon_sano.png) | ![Infarto](docs/imagenes/03_flujo_intracavitario_infarto.png) | ![Tres corazones](docs/imagenes/04_comparacion_tres_corazones_corte.png) | ![Marcha](docs/imagenes/05_marcha_biomecanica_y_costo_metabolico.png) |

---

## Qué Incluye Esta Solución (100% Auto-Contenida y Reconstruible)

1. **Aplicación Nativa DirectX 12 Lista para Usar (`Unreal/Salida_nueva/Windows/BodyDesign.exe`)**:
   - No requiere tener instalado Unreal Engine ni Visual Studio para ejecutarla (únicamente Windows 10/11 x64 y GPU con soporte DirectX 12 / Shader Model 6).
2. **Proyecto Completo de Unreal Engine 5.9 (`Unreal/BodyDesign.uproject` + `Unreal/Source/`)**:
   - Código fuente C++ completo del módulo `BodyDesign`, configuración de renderizado, niveles (`NivelAR.umap`), materiales anatómicos (`Unreal/Content`), mallas base `.glb` (`Unreal/Fuente`) y binarios compilados para UE 5.9.
3. **Hemodinámica y Flujo Intracavitario Ventricular (`Unreal/Guiones/cavidad/` + `Unreal_complemento/2_flujo_sangre/`)**:
   - Solucionador C++17 OpenMP/AVX2 (`cav.cpp` + `comp.bat` con autodetección `vswhere`) y reconstructor volumétrico (`campo.py` → `Content/Datos/flujo.bin` y `vivo_datos.py` → `Content/Datos/vivo.bin`) que modelan el campo de velocidades y vórtices sanguíneos dentro del ventrículo sano frente a tejido post-infarto.
4. **Grafo Anatómico Semántico Offline + Modelo ONNX Incluido (`Unreal/Grafo/`)**:
   - Incluye el paquete del modelo `paraphrase-multilingual-MiniLM-L12-v2` cuantizado en ONNX (`Unreal/Grafo/modelo_significado/`) para reconstruir vectores e índices semánticos **100% sin conexión a Internet ni caché externo de HuggingFace**.
5. **Origen Reconstruible de Modelos 3D y Three.js Local (`Unreal_complemento/3_origen_modelos/`)**:
   - Piezas anatómicas reconstruidas (carótidas, yugulares, vagos, hipoglosos, faciales, pulmones), visor base con `three.module.js` empaquetado localmente sin depender de CDN y exportador `work/tools/exporta.mjs` compatible con Chrome o Microsoft Edge preinstalado en Windows (`package.json` + `package-lock.json` incluidos).
6. **Visor Ligero WebView2 / Three.js + Laboratorio (`Body Design.exe` + `fuente/BodyDesign.cs` + `visor/`)**:
   - Incluye binarios WebView2 y script `Compilar_Lanzador_WebView2.cmd` para recompilar `Body Design.exe` usando únicamente el compilador `csc.exe` integrado de fábrica en Windows.

---

## 1. Instalación Rápida en Cualquier PC (1 Clic)

Como este repositorio y su entrega (`Release v1.0.0`) son **100% públicos**, cualquier persona puede clonarlo y descargar automáticamente los **5 paquetes verificados por `SHA-256`** sin cuenta ni token:

```powershell
git clone https://github.com/abnersasori/body-design-unreal.git
cd body-design-unreal
.\Preparar.cmd
.\Abrir_Body_Design.cmd
```

Si también deseas dejar instaladas de una vez todas las librerías de Python (`requirements.txt`) y Node.js (`glTF-Transform`, `meshoptimizer`, `puppeteer-core`) para regenerar datos o mallas desde cero:

```powershell
.\Instalar_Dependencias.cmd
```

### Si Windows solicita `VCRUNTIME140.dll` o `MSVCP140.dll`
Ejecuta una sola vez el redistribuible oficial firmado por Microsoft incluido tras `Preparar.cmd` en:
`Unreal_complemento\1_instalador\vc_redist.x64.exe`

---

## 2. Paquetes Públicos Verificados (`ASSETS_MANIFEST.json` — `Release v1.0.0`)

| Paquete en GitHub Release | Contenido | Verificación |
|---|---|---|
| `body-design-unreal-win64-app.zip` | Ejecutable nativo DirectX 12 (`Unreal/Salida_nueva/Windows/BodyDesign.exe`) + Visor ligero WebView2/Three.js (`Body Design.exe`, DLLs WebView2 y `visor/`) | `SHA-256` automático |
| `body-design-unreal-project-content.zip` | `Unreal/Content` (`NivelAR.umap`, materiales, `flujo.bin`, `vivo.bin`), `Unreal/Fuente` (`.glb`), `Unreal/Binaries`, `Unreal/Grafo/datos` y `Unreal/Organos` | `SHA-256` automático |
| `body-design-complemento-hemodinamica.zip` | `vc_redist.x64.exe`, datos CFD intracavitarios (`2_flujo_sangre/cavidad`), mallas y herramientas de reconstrucción (`3_origen_modelos` con `three.js` offline) | `SHA-256` automático |
| `body-design-dependencias-grafo-onnx.zip` | Modelo semántico multilingüe ONNX (`paraphrase-multilingual-MiniLM-L12-v2`: `tokenizer.json` + `model_quint8_avx2.onnx`) en `Unreal/Grafo/modelo_significado/` | `SHA-256` automático |
| `body-design-videos-demostracion.zip` | Recorridos completos y demostración comparativa del flujo ventricular en infarto (`Videos/`) | `SHA-256` automático |

Para auditar la integridad de todos los paquetes instalados en cualquier momento:
```powershell
python herramientas\preparar_body_design.py --verificar
```

---

## 3. Guía Completa para Reconstruir Cada Subsistema Desde el Código Fuente

### A. Abrir y recompilar el módulo C++ en Unreal Engine 5.9
- **Requisitos**: **Unreal Engine 5.9** + **Visual Studio 2022** (carga *Desarrollo de juegos con C++*, MSVC v143/14.44 y Windows 10/11 SDK).
- **Pasos**:
  1. Ejecuta `.\Preparar.cmd`.
  2. Abre el proyecto con `.\Abrir_Proyecto_Unreal.cmd` (`Unreal\BodyDesign.uproject`).
  3. Para compilar por línea de comandos (Git Bash):
     ```bash
     export UE_5_9_ROOT="C:/Program Files/Epic Games/UE_5.9"
     bash Unreal/Guiones/compila.sh BodyDesignEditor Development
     bash Unreal/Guiones/compila.sh BodyDesign Shipping
     ```

### B. Recompilar el lanzador C# WebView2 (`Body Design.exe`)
No requiere instalar Visual Studio (usa el compilador `.NET Framework 4.x` integrado en Windows):
```powershell
.\Compilar_Lanzador_WebView2.cmd
```

### C. Reconstruir el flujo sanguíneo ventricular (`cav.cpp` → `flujo.bin`) y la red arterial (`vivo.bin` + `.glb`)
1. Instala las dependencias Python (`pip install -r requirements.txt` o `.\Instalar_Dependencias.cmd`).
2. *(Opcional — recalcular rejillas CFD desde `.dat` con Visual Studio 2022 C++)*:
   ```powershell
   call Unreal\Guiones\cavidad\comp.bat
   Unreal\Guiones\cavidad\cav.exe Unreal_complemento\2_flujo_sangre\cavidad\sano.dat sano2.bin 2 2
   Unreal\Guiones\cavidad\cav.exe Unreal_complemento\2_flujo_sangre\cavidad\infarto.dat infarto2.bin 2 2
   ```
3. Regenerar `Unreal/Content/Datos/flujo.bin`, `Unreal/Content/Datos/vivo.bin` y las mallas `.glb` con `TEXCOORD_2`:
   ```powershell
   python Unreal\Guiones\cavidad\campo.py
   python Unreal\Guiones\vivo_datos.py
   ```

### D. Reconstruir el grafo anatómico semántico (`ONNX` 100% offline)
Con `body-design-dependencias-grafo-onnx.zip` extraído por `Preparar.cmd` en `Unreal/Grafo/modelo_significado/` y `requirements.txt` instalado:
```powershell
python Unreal\Grafo\guiones\comprueba.py
python Unreal\Grafo\guiones\busca.py "arteria coronaria descendente anterior"
```

### E. Reexportar mallas `.glb` base desde `3_origen_modelos` (Node.js + Chrome/Edge)
```powershell
cd Unreal_complemento\3_origen_modelos\work\tools
npm ci
node exporta.mjs
```

---

## Créditos Anatómicos y Atribución de Datos Base
Las mallas anatómicas base provienen de **BodyParts3D** (© The Database Center for Life Science — DBCLS) y **Human Reference Atlas**, distribuidos bajo licencia [**CC BY 4.0**](https://creativecommons.org/licenses/by/4.0/deed.es). Conserva esta atribución al redistribuir derivados de los modelos anatómicos.
