@echo off
setlocal
cd /d "%~dp0"
if not exist "Microsoft.Web.WebView2.Core.dll" (
  call Preparar.cmd
  if errorlevel 1 exit /b 1
)
set "CSC=%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if not exist "%CSC%" (
  echo [ERROR] No se encontro csc.exe de .NET Framework 4.x en %CSC%.
  exit /b 1
)
"%CSC%" /nologo /target:winexe /optimize+ /platform:x64 ^
  /win32manifest:"fuente\app.manifest" ^
  /r:"Microsoft.Web.WebView2.Core.dll" ^
  /r:"Microsoft.Web.WebView2.WinForms.dll" ^
  /r:System.Windows.Forms.dll /r:System.Drawing.dll ^
  /out:"Body Design.exe" "fuente\BodyDesign.cs"
if errorlevel 1 exit /b 1
echo [OK] Lanzador "Body Design.exe" recompilado correctamente desde fuente\BodyDesign.cs.
