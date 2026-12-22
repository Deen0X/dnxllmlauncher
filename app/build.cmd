@echo off
rem Empaqueta el launcher en un ejecutable autocontenido (config fuera: catalog.json + locales).
rem dist/ queda como paquete portable: exe + readme + configuracion + icono.
cd /d "%~dp0"
set PY=C:\Users\Deen0X\AppData\Local\Microsoft\WindowsApps\python.exe
%PY% -m PyInstaller --onefile --noconsole --name DNXLLMLauncher ^
  --icon "%~dp0DNXLLMLauncher.ico" ^
  --add-data "%~dp0static;static" ^
  --add-data "%~dp0catalog.example.json;." ^
  --distpath dist --workpath build --specpath build server.py
if errorlevel 1 exit /b 1
copy /Y dist\DNXLLMLauncher.exe DNXLLMLauncher.exe
copy /Y README.md dist\README.md
copy /Y catalog.example.json dist\catalog.example.json
if not exist dist\locales mkdir dist\locales
copy /Y locales\strings.tsv dist\locales\strings.tsv
copy /Y DNXLLMLauncher.png dist\DNXLLMLauncher.png
echo Paquete en app\dist listo.
