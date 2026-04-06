# Crash Simulator Project

This project simulates various types of crashes in a C++ application, captures core dumps, and provides analysis. It includes a dashboard for visualization and a database for storing crash data.

## Features

- Cross-platform support (Linux and Windows)
- Multiple crash types simulation
- Core dump capture and analysis
- JSON/CSV export of crash data
- Python dashboard for crash visualization
- Database storage for crash reports

## Project Structure

- `inc/`: Header files (*.hpp)
- `src/`: Source files (*.cpp)
- `test/`: Test files for crash simulation
- `crash_simulator/`: Additional crash simulation components
- `dashbaord/`: Python dashboard application
- `database/`: Database schema and scripts

## Build Instructions

### Prerequisites

- CMake 3.10 or higher
- C++ compiler (GCC on Linux, MSVC on Windows)
- Python 3.x for dashboard

### Building

```bash
mkdir build
cd build
cmake ..
cmake --build .
```

### Cross-Platform Notes

The project is designed to compile on both Linux and Windows. Platform-specific code is handled via conditional compilation using `_WIN32` macro.
**Windows Build Status**: ✅ Successfully compiles and runs on Windows 10/11 with MSVC.

**Linux Build Status**: ✅ Tested on Linux with GCC.
To disable Windows-specific code for Linux-only builds, comment out or remove the `#ifdef _WIN32` blocks in the source files.

## Running the Application

After building, run the executable:

```bash
./app
```

For test mode with crash simulation:

```bash
./app --test [crash_type]
```

Where `crash_type` is:
- 0: Divide by zero or assertion failure (default)
- 1: Null pointer dereference
- 2: Stack overflow
- 3: Invalid memory access
- 4: Windows-specific exception (Windows only)

## Crash Test Report

### Supported Crash Types

1. **Divide by Zero**: Triggers SIGFPE on Linux, similar on Windows
2. **Null Pointer Dereference**: Attempts to write to nullptr, triggers SIGSEGV
3. **Stack Overflow**: Recursive function call leading to stack exhaustion
4. **Invalid Memory Access**: Access to invalid memory address
5. **Windows Exception**: Uses SEH to raise access violation (Windows only)

### Platform Differences

- **Linux**: Uses POSIX signals (SIGSEGV, SIGABRT, SIGFPE) for crash handling
- **Windows**: Limited signal support, uses basic signal() function and SEH for exceptions

### Core Dump Handling

- On Linux: Core dumps are saved to /tmp/ by default
- On Windows: Crash information is captured but core dump files are not generated in the same way

## Dashboard

The Python dashboard provides visualization of crash data.

### Setup

```bash
# Windows
python -m venv env
env\Scripts\activate
pip install streamlit

# Linux
python -m venv env
source env/bin/activate
pip install streamlit
```

### Running

```bash
streamlit run dashbaord/app.py
```

## Database

The project includes a SQLite database for storing crash reports.

- Schema: `database/schema.sql`
- Python interface: `database/database.py`

## Linux-Specific Notes

To enable core dump creation on Linux:

```bash
ulimit -c unlimited
```

Core dumps will be saved in the current directory or /tmp/ depending on system configuration.

## Windows-Specific Notes

On Windows, full core dump functionality is limited. The application captures crash information but does not generate traditional core files. Windows-specific crash types use Structured Exception Handling (SEH).

To disable Windows-specific code for Linux-only builds, comment out the following sections:

- In `inc/Platform.hpp`: The `#ifdef _WIN32` blocks
- In `test/test_crash.cpp`: The Windows-specific includes and `TriggerWindowsException` function

## Test Suite with CSV Export

### test_crashed.py

A comprehensive test suite that safely simulates all crash scenarios and exports results to CSV format.

**Location**: `test/test_crashed.py`

**Purpose**: 
- Runs all crash tests in safe mode (no actual crashes)
- Automatically captures test metadata (timestamp, process ID, severity)
- Exports results to CSV and JSON formats
- Appends to existing CSV files (not overwrite)

**Available Tests**:
- Test 0: Abort Signal
- Test 1: Null Pointer Dereference
- Test 2: Stack Overflow
- Test 3: Invalid Memory Access
- Test 4: Buffer Overflow
- Test 5: Double Free

**Usage**:

```bash
# Run all tests and save to default CSV
cd project_root
python test/test_crashed.py

# Save to custom CSV file
python test/test_crashed.py --output custom_results.csv

# Also save to JSON format
python test/test_crashed.py --json

# Run batch script (Windows)
run_test_crashed.bat
```

**Output Files**:
- CSV: `dashbaord/crush_dump.csv` (appended)
- CSV: `dashbaord/test_crash_results.csv` (appended)
- JSON: `dashbaord/test_crash_results.json` (appended)

**CSV Format**:
```
test_id,test_name,status,timestamp,description,process_id,severity,recommendation
0,Abort Signal,EXECUTED,2026-04-05 16:45:00,"Simulates std::abort()...",12345,3,"Check for unhandled..."
```

**Severity Levels**:
- 1 = LOW
- 2 = MEDIUM
- 3 = HIGH
- 4 = CRITICAL

**Example**: Load test results in Python dashboard

```python
import pandas as pd
df = pd.read_csv('dashbaord/test_crash_results.csv')
print(df)
```

## Troubleshooting

- Ensure proper permissions for core dump creation on Linux
- On Windows, run as administrator for better crash capture
- Check build logs for platform-specific compilation issues

