@echo off
setlocal
cd /d "%~dp0"
if not exist "Unreal\Content" (
  call Preparar.cmd
  if errorlevel 1 exit /b 1
)
start "" "%~dp0Unreal\BodyDesign.uproject"
