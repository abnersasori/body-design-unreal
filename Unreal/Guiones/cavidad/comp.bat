@call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
@cd /d "%~dp0"
@cl /nologo /O2 /arch:AVX2 /fp:fast /openmp:llvm /EHsc /std:c++17 /D_USE_MATH_DEFINES /D_CRT_SECURE_NO_WARNINGS cav.cpp /Fe:cav.exe
