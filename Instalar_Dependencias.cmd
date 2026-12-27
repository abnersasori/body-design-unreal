@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
python -X utf8 "herramientas\preparar_body_design.py" --instalar-dependencias %*
if errorlevel 1 (
  echo.
  echo Revisa el mensaje anterior. Asegurate de tener Python 3.10+ en PATH.
  pause
  exit /b 1
)
