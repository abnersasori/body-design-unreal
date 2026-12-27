#!/bin/bash
# corre.sh guion.py [opciones]: ejecuta un guion dentro de Unreal, sin ventana ni sonido
D='@BODY_DESIGN_ROOT@/Unreal'; g=$1; shift
exec "@UE_5_9_ROOT@/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$D/BodyDesign.uproject" "-ExecutePythonScript=$D/Guiones/$g" -RenderOffscreen -unattended -nosplash -nosound -nopause -NoLiveCoding -DisablePlugins=UdpMessaging,TcpMessaging,TraceUtilities,EditorTraceUtilities -traceautostart=0 -ddc=BodyGraph "-LocalDataCachePath=$D/DerivedDataCache" "-abslog=$D/Saved/Logs/${g%.py}.log" -stdout -FullStdOutLogOutput "$@"
