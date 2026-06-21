@echo off
setlocal

where py >nul 2>nul
if %errorlevel% neq 0 (
    echo Python launcher "py" was not found.
    echo Install Python 3 from python.org, then try again.
    exit /b 1
)

py -3 -m luccio_carlo_restaurant
endlocal
