#!/bin/bash
# graba.sh tomas.json: graba las tomas sin ventana ni sonido
D='@BODY_DESIGN_ROOT@/Unreal'
MSYS2_ARG_CONV_EXCL="*" timeout ${T:-560} "@UE_5_9_ROOT@/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$D/BodyDesign.uproject" /Game/Visor/NivelAR -game "-VideoBody=$1" -RenderOffscreen -ResX=${X:-1920} -ResY=${Y:-1080} -ForceRes -unattended -nosplash -nosound -nopause -DisablePlugins=UdpMessaging,TcpMessaging,TraceUtilities,EditorTraceUtilities -traceautostart=0 -ddc=BodyGraph "-LocalDataCachePath=$D/DerivedDataCache" "-abslog=$D/Saved/Logs/graba.log" >/dev/null 2>&1
grep -aE "BODY|Fatal|LogMaterial.*(Error|Fail)|LogScript: (Warning|Error)|error X" "$D/Saved/Logs/graba.log" | cut -c1-300 | sort -u -k2 | tail -40
