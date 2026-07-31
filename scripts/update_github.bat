@echo off
setlocal

set /p msg=Commit message: 
if "%msg%"=="" set msg=Update ZZMI Mesh Analyzer Pro

git add .
git commit -m "%msg%"
git push

if errorlevel 1 (
    echo.
    echo Update failed.
) else (
    echo.
    echo Update complete.
)
pause
