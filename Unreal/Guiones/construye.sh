#!/bin/bash
# construye.sh [guion...]: ejecuta los guiones en un Unreal oculto y lo cierra
cd "$(dirname "$0")"; rm -f uno.log; printf "import unreal, io, contextlib, traceback\nD = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Guiones/'\no = io.StringIO()\nwith contextlib.redirect_stdout(o):\n    for f in '$*'.split():\n        try: exec(compile(open(D + f, encoding='utf8').read(), f, 'exec'), {'__name__': 'guion', 'D': D})\n        except BaseException: print(traceback.format_exc())\nopen(D + 'uno.log', 'w', encoding='utf8').write(o.getvalue())\nunreal.SystemLibrary.quit_editor()\n" > uno.py
case " $* " in *" app.py "*) rm -f ../Content/Visor/BP_Visor.uasset ../Content/Visor/BP_Modo.uasset ../Content/Visor/Vacio.umap ../Content/Visor/NivelAR.umap;; esac
rm -f ../Saved/Logs/uno.log; ./corre_vivo.sh uno.py >/dev/null 2>&1; cat uno.log; grep -aE "Log(Blueprint.*|Script|Python): (Warning|Error)" ../Saved/Logs/uno.log | cut -c1-300 | tail -8
