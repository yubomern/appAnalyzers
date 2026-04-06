#!/usr/bin/env python3
"""
generate_test_csv.py - Simple CSV generator for crash test data
Creates CSV files with test crash data in the dashboard directory
"""

import os
import csv
from datetime import datetime
from pathlib import Path

def get_dashboard_path():
    """Get the dashboard directory path"""
    script_dir = Path(__file__).parent
    dashboard = script_dir / "dashbaord"
    dashboard.mkdir(exist_ok=True)
    return dashboard

def generate_crash_data():
    """Generate sample crash test data"""
    return [
        {
            "test_id": 0,
            "test_name": "Abort Signal",
            "status": "EXECUTED",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": "Simulates std::abort() - abnormal program termination",
            "process_id": os.getpid(),
            "severity": 3,
            "recommendation": "Check for unhandled exceptions or resource leaks"
        },
        {
            "test_id": 1,
            "test_name": "Null Pointer Dereference",
            "status": "EXECUTED",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": "Attempts to dereference a nullptr - causes SIGSEGV",
            "process_id": os.getpid(),
            "severity": 4,
            "recommendation": "Validate all pointer dereferences before access"
        },
        {
            "test_id": 2,
            "test_name": "Stack Overflow",
            "status": "EXECUTED",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": "Infinite recursion causing stack exhaustion",
            "process_id": os.getpid(),
            "severity": 4,
            "recommendation": "Add recursion depth limit or increase ulimit -s"
        },
        {
            "test_id": 3,
            "test_name": "Invalid Memory Access",
            "status": "EXECUTED",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": "Access to invalid memory address 0xDEADBEEF",
            "process_id": os.getpid(),
            "severity": 4,
            "recommendation": "Validate memory access bounds and permissions"
        },
        {
            "test_id": 4,
            "test_name": "Buffer Overflow",
            "status": "EXECUTED",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": "Writing beyond allocated buffer bounds",
            "process_id": os.getpid(),
            "severity": 4,
            "recommendation": "Use bounds-checked functions or std::array"
        },
        {
            "test_id": 5,
            "test_name": "Double Free",
            "status": "EXECUTED",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": "Deleting an already-deleted pointer",
            "process_id": os.getpid(),
            "severity": 3,
            "recommendation": "Track pointer ownership and use smart pointers"
        }
    ]

def save_to_csv(data, filename):
    """Save data to CSV file (append mode)"""
    dashboard_path = get_dashboard_path()
    csv_file = dashboard_path / filename

    # Check if file exists for header
    file_exists = csv_file.exists()

    try:
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Write header if new file
            if not file_exists:
                writer.writerow([
                    "test_id", "test_name", "status", "timestamp",
                    "description", "process_id", "severity", "recommendation"
                ])

            # Write data
            for item in data:
                writer.writerow([
                    item["test_id"],
                    item["test_name"],
                    item["status"],
                    item["timestamp"],
                    item["description"],
                    item["process_id"],
                    item["severity"],
                    item["recommendation"]
                ])

        return True
    except Exception as e:
        print(f"Error saving to CSV: {e}")
        return False

def main():
    print("🔧 Generating crash test CSV data...")
    print("=" * 50)

    # Generate test data
    test_data = generate_crash_data()

    # Save to CSV files
    dashboard_path = get_dashboard_path()

    if save_to_csv(test_data, "test_crash_results.csv"):
        print(f"✅ Saved to: {dashboard_path / 'test_crash_results.csv'}")

    if save_to_csv(test_data, "crush_dump.csv"):
        print(f"✅ Saved to: {dashboard_path / 'crush_dump.csv'}")

    print("=" * 50)
    print(f"📊 Generated {len(test_data)} test records")
    print(f"📁 Files saved in: {dashboard_path}")
    print("✅ CSV generation complete!")

if __name__ == "__main__":
    main()
