#!/bin/bash
# mide.sh etiqueta [opciones]: visor oculto, hace recorrido.jsonl SIN la prueba de física (-PruebaBodyCorta) y da los ms medios de
# cada vista. Las fotos van a Fotos/realismo/juego_<etiqueta>/ y el registro a Saved/Logs/mide_<etiqueta>.log
D='@BODY_DESIGN_ROOT@/Unreal'; e=$1; shift; S="$D/Saved/Screenshots/WindowsEditor"; F="$D/Fotos/realismo/juego_$e"; mkdir -p "$F"; m=$(mktemp); L="$D/Saved/Logs/mide_$e.log"
MSYS2_ARG_CONV_EXCL="*" timeout ${T:-240} "@UE_5_9_ROOT@/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$D/BodyDesign.uproject" /Game/Visor/Nivel -game -PruebaBodyCorta -RenderOffscreen -ResX=1600 -ResY=900 -ForceRes -unattended -nosplash -nosound -nopause -DisablePlugins=UdpMessaging,TcpMessaging,TraceUtilities,EditorTraceUtilities -traceautostart=0 -ddc=BodyGraph "-LocalDataCachePath=$D/DerivedDataCache" "-abslog=$L" "$@" >/dev/null 2>&1; r=$?
echo "$e (salida $r): $(grep -a 'BODY paso' "$L" | grep -E ' calienta|_b[0-9]* ' | sed -E 's/.*paso [0-9]+ ([a-z_0-9]+).*ms ([0-9.]{1,6}).*/\1=\2/' | tr '\n' ' ')"
grep -aE "BODY sangre lista|Fatal|Failed to compile" "$L" | cut -c1-200 | head -5; find "$S" -name '*.png' -newer $m -exec mv {} "$F/" \; ; rm -f $m; ls "$F"
