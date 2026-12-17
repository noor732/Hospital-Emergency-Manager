@echo off
cd /d "%~dp0"
set "PATH=C:\msys64\ucrt64\bin;C:\msys64\usr\bin;%PATH%"
echo Building C++ GUI backend...
"C:\msys64\ucrt64\bin\g++.exe" -std=c++17 -Wall -Wextra gui_backend.cpp -o Hospital_GUI_Backend.exe
if errorlevel 1 (
  echo BUILD FAILED. Please check errors above.
  pause
  exit /b 1
)
echo BUILD SUCCESSFUL!
pause
