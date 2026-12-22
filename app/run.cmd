@echo off
rem DNX LLM Launcher — usa el ejecutable si existe; si no, el modo desarrollo.
cd /d "%~dp0"
if exist DNXLLMLauncher.exe (
  DNXLLMLauncher.exe --port 18890
) else (
  python server.py --port 18890
)
pause
