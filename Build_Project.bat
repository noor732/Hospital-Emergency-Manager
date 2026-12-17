@echo off
cd /d "%~dp0"

set "PATH=C:\msys64\ucrt64\bin;C:\msys64\usr\bin;%PATH%"

echo Building Hospital Emergency Manager...

"C:\msys64\ucrt64\bin\g++.exe" -std=c++17 -Wall -Wextra main.cpp -o HospitalEmergencyManager.exe

if errorlevel 1 (
    echo BUILD FAILED
    pause
    exit /b 1
)
echo BUILD SUCCESSFUL!
pause