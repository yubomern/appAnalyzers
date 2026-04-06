#!/usr/bin/env python3
"""
Generate sample crash data for all test types and add to dashboard CSV
"""

import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path

def generate_sample_crash_data():
    """Generate sample data for all crash types"""
    base_time = datetime.now()

    sample_data = []

    crash_types = [
        (0, "SIGABRT (Abort Signal) - Original Test", "HIGH", "Check for unhandled exceptions or resource leaks"),
        (1, "SIGSEGV (Null Pointer Dereference)", "CRITICAL", "Validate all pointer dereferences before access"),
        (2, "Stack Overflow", "CRITICAL", "Check for infinite recursion or oversized stack allocations"),
        (3, "Invalid Memory Access", "CRITICAL", "Validate memory access bounds and permissions"),
    ]

    for i, (fault_type, fault_name, severity, recommendation) in enumerate(crash_types):
        # Generate multiple samples per type with slight time variations
        for j in range(2):  # 2 samples per crash type
            timestamp = base_time + timedelta(minutes=i*5 + j, seconds=random.randint(0, 59))

            record = {
                'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'unix_timestamp': int(timestamp.timestamp()),
                'fault_type': fault_type,
                'file': f'C:\\Users\\hp\\Desktop\\wetransfer_projet_w10_2026-04-05_1645\\projet_w10\\test\\test_crash.cpp',
                'line': 50 + fault_type * 10,
                'function': '',
                'process_id': 1000 + random.randint(1, 100),
                'thread_id': 2000 + random.randint(1, 100),
                'stack_depth': random.randint(5, 15),
                'cpu_usage_percent': round(random.uniform(10, 90), 2),
                'memory_used_kb': random.randint(100000, 500000),
                'memory_total_kb': 16553776,  # 16GB
                'thread_count': random.randint(1, 8),
                'process_name': 'CoreDumpApp.exe',
                'probable_cause': f'Simulated {fault_name.lower()}',
                'severity': severity,
                'recommendation': recommendation,
                'confidence_score': random.randint(70, 95)
            }
            sample_data.append(record)

    return pd.DataFrame(sample_data)

def main():
    dashbaord_dir = Path(__file__).parent
    csv_path = dashbaord_dir / "crush_dump.csv"

    print("Generating sample crash data for all test types...")

    # Generate new sample data
    new_df = generate_sample_crash_data()

    # Load existing data if present
    existing_df = pd.DataFrame()
    if csv_path.exists():
        try:
            existing_df = pd.read_csv(csv_path, on_bad_lines='skip')
            print(f"Loaded {len(existing_df)} existing records")
        except Exception as e:
            print(f"Error loading existing CSV: {e}")
            # Create fresh file if corrupted
            existing_df = pd.DataFrame()

    # Combine data
    combined_df = pd.concat([existing_df, new_df], ignore_index=True)

    # Remove duplicates based on timestamp and fault_type
    combined_df = combined_df.drop_duplicates(subset=['timestamp', 'fault_type'], keep='last')

    # Sort by timestamp
    combined_df = combined_df.sort_values('unix_timestamp')

    # Save to CSV
    combined_df.to_csv(csv_path, index=False)

    print(f"Added {len(new_df)} new crash records")
    print(f"Total records in CSV: {len(combined_df)}")
    print(f"Saved to: {csv_path}")

    # Show summary
    print("\nCrash Type Summary:")
    summary = combined_df.groupby('fault_type').size()
    for fault_type, count in summary.items():
        fault_names = {
            0: "SIGABRT (Original Test)",
            1: "SIGSEGV (Null Pointer)",
            2: "Stack Overflow",
            3: "Invalid Memory Access"
        }
        print(f"  Type {fault_type}: {fault_names.get(fault_type, f'Type {fault_type}')} - {count} records")

if __name__ == "__main__":
    main()