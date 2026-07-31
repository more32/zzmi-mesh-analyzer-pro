@echo off
setlocal

echo ==========================================
echo ZZMI Mesh Analyzer Pro - GitHub Upload
echo ==========================================
echo.

where git >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Git is not installed or not in PATH.
    echo Install Git for Windows first.
    pause
    exit /b 1
)

if not exist ".git" (
    git init
    if errorlevel 1 goto :error
)

git branch -M main
git add .
git commit -m "Initial upload of ZZMI Mesh Analyzer Pro"

git remote remove origin >nul 2>nul
git remote add origin https://github.com/more32/zzmi-mesh-analyzer-pro.git
git push -u origin main

if errorlevel 1 goto :error

echo.
echo Upload complete.
pause
exit /b 0

:error
echo.
echo Upload failed. Check GitHub login, repository name, and Git permissions.
pause
exit /b 1
