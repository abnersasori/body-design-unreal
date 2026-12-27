@echo off
setlocal
cd /d "%~dp0"
if not exist "Unreal\Salida_nueva\Windows\BodyDesign.exe" (
  call Preparar.cmd
  if errorlevel 1 exit /b 1
)
start "" "%~dp0Unreal\Salida_nueva\Windows\BodyDesign.exe" %*
