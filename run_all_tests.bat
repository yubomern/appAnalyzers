@echo off
REM run_all_tests.bat - Run all crash test executables and generate CSV data

cd /d "%~dp0"

echo ╔════════════════════════════════════════════════════════════════════╗
echo ║  Crash Test Suite - Run All Tests and Generate CSV Data          ║
echo ╚════════════════════════════════════════════════════════════════════╝

echo.
echo [1/4] Running CoreDumpApp.exe --test safe...
cd build\Debug
if exist CoreDumpApp.exe (
    CoreDumpApp.exe --test safe
    echo    ✅ CoreDumpApp completed
) else (
    echo    ❌ CoreDumpApp.exe not found
)

echo.
echo [2/4] Running test_crashed_analyzer.exe...
if exist test_crashed_analyzer.exe (
    test_crashed_analyzer.exe
    echo    ✅ test_crashed_analyzer completed
) else (
    echo    ❌ test_crashed_analyzer.exe not found
)

echo.
echo [3/4] Running Python test script...
cd ..\..
if exist test\test_crashed.py (
    python test\test_crashed.py --json
    echo    ✅ Python test script completed
) else (
    echo    ❌ test\test_crashed.py not found
)

echo.
echo [4/4] Checking generated CSV files...
if exist dashbaord\crush_dump.csv (
    echo    ✅ crush_dump.csv exists
    for /f %%A in ('type dashbaord\crush_dump.csv ^| find /c ","') do echo       Lines: %%A
) else (
    echo    ❌ crush_dump.csv not found
)

if exist dashbaord\test_crash_results.csv (
    echo    ✅ test_crash_results.csv exists
    for /f %%A in ('type dashbaord\test_crash_results.csv ^| find /c ","') do echo       Lines: %%A
) else (
    echo    ❌ test_crash_results.csv not found
)

echo.
echo ╔════════════════════════════════════════════════════════════════════╗
echo ║  Test Suite Complete - CSV files saved in dashbaord\ directory    ║
echo ╚════════════════════════════════════════════════════════════════════╝

pause
