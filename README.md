# Body Design Unreal (`abnersasori/body-design-unreal`)

> **Repositorio Público** · Categoría: [**Mega Proyectos**](https://github.com/abnersasori/mega-proyecto)

Simulador anatómico, cardiovascular y biomecánico humano en tiempo real construido sobre **Unreal Engine 5.9 (C++ / DirectX 12 / Shader Model 6)** acompañado de un solucionador numérico propio en C++/Python para flujo sanguíneo intracavitario ventricular (comparación fisiológica **corazón sano vs. infarto agudo de miocardio**), cinemática de marcha humana, disección multicapa de sistemas anatómicos y buscador semántico por grafo anatómico.

---

## Qué Incluye Esta Solución

1. **Aplicación Nativa Empaquetada Lista para Usar (`Unreal/Salida_nueva/Windows/BodyDesign.exe`)**:
   - No requiere tener instalado Unreal Engine ni Visual Studio para ejecutarla (únicamente Windows 10/11 x64 y GPU con soporte DirectX 12 / Shader Model 6).
2. **Proyecto Completo de Unreal Engine 5.9 (`Unreal/BodyDesign.uproject` + `Unreal/Source/`)**:
   - Código fuente C++ del módulo `BodyDesign`, configuración de renderizado, materiales anatómicos (`Unreal/Content`), mallas base `.glb` (`Unreal/Fuente`) y binarios compilados para UE 5.9.
3. **Hemodinámica y Flujo Intracavitario Ventricular (`Unreal/Guiones/cavidad/` + `Unreal_complemento/2_flujo_sangre/`)**:
   - Solucionador C++ (`cav.cpp`) y reconstructor volumétrico (`campo.py` → `Content/Datos/flujo.bin` y `vivo.bin`) que modelan el campo de velocidades y vórtices sanguíneos dentro del ventrículo en estado sano frente a tejido post-infarto.
4. **Biomecánica de la Marcha, Órganos y Grafo Anatómico (`Unreal/Caminar/`, `Unreal/Organos/`, `Unreal/Grafo/`)**:
   - Ciclo de locomoción musculoesquelética, generación procedural/valvular de órganos y grafo semántico de estructuras anatómicas.
5. **Visor Ligero WebView2 / Three.js (`Body Design.exe` + `fuente/BodyDesign.cs` + `visor/`)**:
   - Primera edición ligera en C# + WebView2 + Three.js incluida como visor rápido complementario.

---

## Instalación y Uso Rápido en Cualquier PC (Windows 10/11 x64)

Como este repositorio y su entrega (`Release v1.0.0`) son **100% públicos**, cualquier persona puede clonarlo y descargar automáticamente todos los binarios y activos verificados por `SHA-256` sin necesidad de cuenta ni token:

```powershell
git clone https://github.com/abnersasori/body-design-unreal.git
cd body-design-unreal
.\Preparar.cmd
.\Abrir_Body_Design.cmd
```

*(Solo se necesita Git y Python 3.10+ en `PATH` para que `Preparar.cmd` descargue y verifique los paquetes públicos del Release).*

### Si Windows solicita `VCRUNTIME140.dll` / `MSVCP140.dll`
Ejecuta una sola vez el redistribuible oficial de Microsoft incluido tras `Preparar.cmd` en:
`Unreal_complemento\1_instalador\vc_redist.x64.exe`

---

## Abrir y Editar el Proyecto en Unreal Engine 5.9

1. Ejecuta `.\Preparar.cmd` para restaurar `Unreal/Content`, `Unreal/Fuente`, `Unreal/Binaries` y `Unreal/Grafo`.
2. Instala **Unreal Engine 5.9** (y **Visual Studio 2022** con *Desktop development with C++*, MSVC 14.44 y Windows SDK 10.0.22621 si deseas recompilar el código C++ en `Unreal/Source/`).
3. Abre `Unreal\BodyDesign.uproject` (o ejecuta `.\Abrir_Proyecto_Unreal.cmd`).

---

## Estructura del Repositorio

| Ruta | Contenido |
| :--- | :--- |
| `Unreal/BodyDesign.uproject` | Descriptor del proyecto para Unreal Engine 5.9. |
| `Unreal/Source/` | Código fuente C++ del módulo `BodyDesign`. |
| `Unreal/Config/` y `Unreal/Build/` | Configuración del motor, perfiles gráficos DX12 e íconos. |
| `Unreal/Guiones/` | Solucionador C++ de cavidad ventricular (`cavidad/cav.cpp`), integración de campos (`campo.py`, `vivo_datos.py`) y automatización. |
| `Unreal/Caminar/` | Scripts y datos de cinemática y mallas de marcha humana. |
| `Unreal/Organos/guiones/` | Modelado geométrico y valvular de órganos. |
| `Unreal/Grafo/guiones/` | Construcción y actualización del grafo semántico anatómico. |
| `fuente/` y `visor/` | Código C# (`BodyDesign.cs`) y visor Three.js de la primera edición ligera. |
| `Unreal_complemento/LEEME.md` | Guía técnica detallada para regenerar `flujo.bin`, `vivo.bin` y modelos desde los datos de cavidad. |
| `ASSETS_MANIFEST.json` | Manifiesto `SHA-256` de los 4 paquetes públicos alojados en GitHub Releases (`v1.0.0`). |

---

## Créditos y Atribución de Modelos Anatómicos (`CC BY 4.0`)

Las mallas anatómicas base provienen de atlas científicos abiertos bajo licencia **Creative Commons Attribution 4.0 International (`CC BY 4.0`)**:
- **BodyParts3D**, © The Database Center for Life Science (**DBCLS**), licenciado bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Human Reference Atlas (HRA)**, HuBMAP / Indiana University, licenciado bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Al redistribuir o derivar modelos anatómicos de este repositorio, conserva siempre esta atribución.
