@echo off
setlocal ENABLEDELAYEDEXPANSION

echo ==========================================
echo   ALICE HALCYON AI - BUILD SCRIPT
echo ==========================================
echo.

:: Ask for EXE name
set /p EXENAME=Enter the name for the new EXE (no .exe): 

if "%EXENAME%"=="" (
    echo ERROR: You must enter a name.
    pause
    exit /b
)

echo.
echo Building: %EXENAME%.exe
echo.

:: Clean old builds
echo Cleaning old build files...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
del /q *.spec 2>nul

echo Clean complete.
echo.

:: Build command
echo Running PyInstaller...
python -m PyInstaller ^
 --onefile ^
 --windowed ^
 --name %EXENAME% ^
 --icon alice_app\assets\alice_icon.ico ^
 --add-data "alice_app;alice_app" ^
 alice_app\main.py

echo.
echo ==========================================
echo   BUILD COMPLETE
echo ==========================================
echo.

if exist dist\%EXENAME%.exe (
    echo SUCCESS!
    echo EXE created at:
    echo dist\%EXENAME%.exe
) else (
    echo ERROR: Build failed.
)

echo.
pause
