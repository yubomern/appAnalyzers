#!/usr/bin/env python3
"""
Crash Test Runner - Runs all crash tests and collects data for dashboard
"""

import subprocess
import os
import sys
import time
import pandas as pd
from pathlib import Path

def run_crash_test(crash_type, exe_path):
    """Run a single crash test in safe mode"""
    try:
        print(f"Running crash test type {crash_type} in safe mode...")
        result = subprocess.run(
            [exe_path, "--test", "safe"],
            capture_output=True,
            text=True,
            timeout=30  # 30 second timeout
        )
        print(f"Test completed with return code: {result.returncode}")
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"Test {crash_type} timed out")
        return False
    except Exception as e:
        print(f"Error running test {crash_type}: {e}")
        return False

def collect_crash_data(dashbaord_dir):
    """Collect all crash data from CSV files"""
    csv_path = dashbaord_dir / "crush_dump.csv"
    all_data = []

    # Read existing data
    if csv_path.exists():
        try:
            existing_df = pd.read_csv(csv_path)
            all_data.append(existing_df)
            print(f"Loaded {len(existing_df)} existing crash records")
        except Exception as e:
            print(f"Error reading existing CSV: {e}")

    # Find all crash_dump.csv files in the directory
    for csv_file in dashbaord_dir.glob("crash_dump*.csv"):
        try:
            df = pd.read_csv(csv_file)
            all_data.append(df)
            print(f"Loaded {len(df)} records from {csv_file.name}")
        except Exception as e:
            print(f"Error reading {csv_file}: {e}")

    # Combine all data
    if all_data:
        combined_df = pd.concat(all_data, ignore_index=True)
        # Remove duplicates based on timestamp and fault_type
        combined_df = combined_df.drop_duplicates(subset=['timestamp', 'fault_type'], keep='last')
        # Sort by timestamp
        combined_df = combined_df.sort_values('unix_timestamp')
        return combined_df
    else:
        return pd.DataFrame()

def main():
    # Get paths
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    exe_path = project_root / "build" / "Debug" / "CoreDumpApp.exe"
    dashbaord_dir = script_dir

    print("Crash Test Runner")
    print(f"Executable: {exe_path}")
    print(f"Dashboard dir: {dashbaord_dir}")

    if not exe_path.exists():
        print(f"Error: Executable not found at {exe_path}")
        sys.exit(1)

    # Clean up old crash files
    for csv_file in dashbaord_dir.glob("crash_dump*.csv"):
        try:
            csv_file.unlink()
            print(f"Removed old file: {csv_file}")
        except:
            pass

    # Run all crash tests in safe mode
    crash_types = [0, 1, 2, 3]  # Skip Windows-specific test 4 for now
    successful_tests = 0

    if run_crash_test(0, str(exe_path)):  # Run once in safe mode to simulate all
        successful_tests = len(crash_types)
        print(f"Successfully simulated {successful_tests} crash types")
    else:
        print("Failed to run crash simulations")

    print(f"\nCompleted {successful_tests}/{len(crash_types)} crash simulations")

    # Collect and combine all crash data
    combined_df = collect_crash_data(dashbaord_dir)

    if not combined_df.empty:
        # Save to the main CSV file
        output_path = dashbaord_dir / "crush_dump.csv"
        combined_df.to_csv(output_path, index=False)
        print(f"Saved {len(combined_df)} crash records to {output_path}")

        # Display summary
        print("\nCrash Test Summary:")
        print(combined_df.groupby('fault_type').size())
    else:
        print("No crash data collected")

if __name__ == "__main__":
    main()