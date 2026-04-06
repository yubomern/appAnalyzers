@echo off
REM run_test_crashed.bat - Run test_crashed.py test suite

cd /d "%~dp0"

echo ╔════════════════════════════════════════════════════════════════════╗
echo ║  Crash Test Suite - CSV Export Runner                             ║
echo ╚════════════════════════════════════════════════════════════════════╝

python test\test_crashed.py --json

pause
