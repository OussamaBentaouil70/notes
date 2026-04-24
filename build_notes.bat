@echo off
setlocal
set NAME=NotePad
set ICON=app.ico
set PKG_DIR=dist\%NAME%
echo Building distribution: %NAME% (onedir) with icon %ICON%
echo This will create a dist\%NAME% directory containing the executable and a data/ folder.
echo If pyinstaller is not in PATH, run from a Python environment where PyInstaller is installed.
pyinstaller --onedir --windowed --name %NAME% --icon %ICON% app.py
if %errorlevel% neq 0 (
  echo Build failed. See above for errors.
  exit /b 1
)
echo Ensuring data folder exists...
if not exist "%PKG_DIR%\data" mkdir "%PKG_DIR%\data"
echo Creating launcher and README inside %PKG_DIR%...
> "%PKG_DIR%\start_notepad.bat" (
  echo @echo off
  echo cd /d "%~dp0"
  echo start "" ".\NotePad.exe"
)
> "%PKG_DIR%\README.txt" (
  echo This directory contains a portable onedir distribution of NotePad.
  echo Executable: NotePad.exe
  echo Data folder: data\ (will be created on first run to store notes.db)
  echo To run: double-click start_notepad.bat or NotePad.exe in this folder.
)
echo Done. Distribution ready at %PKG_DIR%.
pause
endlocal
