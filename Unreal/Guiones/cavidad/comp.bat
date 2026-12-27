@echo off
setlocal
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
set "VSINSTALL="
if exist "%VSWHERE%" (
  for /f "usebackq tokens=*" %%i in (`"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VSINSTALL=%%i"
)
if not defined VSINSTALL (
  if exist "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" set "VSINSTALL=C:\Program Files\Microsoft Visual Studio\2022\Community"
  if exist "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" set "VSINSTALL=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools"
)
if not defined VSINSTALL (
  echo [ERROR] No se encontro Visual Studio 2022 con herramientas C++ x64.
  exit /b 1
)
call "%VSINSTALL%\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
cl /nologo /O2 /arch:AVX2 /fp:fast /openmp:llvm /EHsc /std:c++17 /D_USE_MATH_DEFINES /D_CRT_SECURE_NO_WARNINGS cav.cpp /Fe:cav.exe
