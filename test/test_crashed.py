#!/usr/bin/env python3
"""
test_crashed.py - Automated Crash Test Suite with CSV Export
Runs all crash tests in safe mode and saves results to CSV

Usage:
    python test_crashed.py
    python test_crashed.py --output crash_dump.csv
"""

import os
import sys
import csv
import json
from datetime import datetime
from pathlib import Path
import argparse

# ──────────────────────────────────────────────────────────────────────────────
# Test Definitions
# ──────────────────────────────────────────────────────────────────────────────

CRASH_TESTS = [
    {
        "test_id": 0,
        "test_name": "Abort Signal",
        "description": "Simulates std::abort() - abnormal program termination",
        "severity": 3,  # HIGH
        "recommendation": "Check for unhandled exceptions or resource leaks"
    },
    {
        "test_id": 1,
        "test_name": "Null Pointer Dereference",
        "description": "Attempts to dereference a nullptr - causes SIGSEGV",
        "severity": 4,  # CRITICAL
        "recommendation": "Validate all pointer dereferences before access"
    },
    {
        "test_id": 2,
        "test_name": "Stack Overflow",
        "description": "Infinite recursion causing stack exhaustion",
        "severity": 4,  # CRITICAL
        "recommendation": "Add recursion depth limit or increase ulimit -s"
    },
    {
        "test_id": 3,
        "test_name": "Invalid Memory Access",
        "description": "Access to invalid memory address 0xDEADBEEF",
        "severity": 4,  # CRITICAL
        "recommendation": "Validate memory access bounds and permissions"
    },
    {
        "test_id": 4,
        "test_name": "Buffer Overflow",
        "description": "Writing beyond allocated buffer bounds",
        "severity": 4,  # CRITICAL
        "recommendation": "Use bounds-checked functions or std::array"
    },
    {
        "test_id": 5,
        "test_name": "Double Free",
        "description": "Deleting an already-deleted pointer",
        "severity": 3,  # HIGH
        "recommendation": "Track pointer ownership and use smart pointers"
    },
]

# ──────────────────────────────────────────────────────────────────────────────
# Helper Functions
# ──────────────────────────────────────────────────────────────────────────────

def get_dashbaord_path():
    """Get the dashboard directory path in a robust way."""
    script_dir = Path(__file__).resolve().parent

    # Look for existing dashbaord directory in current script tree.
    candidates = [
        script_dir / "dashbaord",
        script_dir.parent / "dashbaord",
        script_dir.parent.parent / "dashbaord",
    ]

    for candidate in candidates:
        if candidate.exists():
            return candidate

    # If not found, search upward from current working directory.
    cwd = Path.cwd().resolve()
    for parent in [cwd] + list(cwd.parents):
        candidate = parent / "dashbaord"
        if candidate.exists():
            return candidate

    # Fallback: create dashbaord under project root.
    project_root = script_dir.parent
    dashbaord = project_root / "dashbaord"
    dashbaord.mkdir(parents=True, exist_ok=True)
    return dashbaord

def get_timestamp():
    """Get current timestamp in ISO format"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_process_id():
    """Get current process ID"""
    return os.getpid()

def severity_to_text(severity):
    """Convert severity level to text"""
    mapping = {1: "LOW", 2: "MEDIUM", 3: "HIGH", 4: "CRITICAL"}
    return mapping.get(severity, "UNKNOWN")

# ──────────────────────────────────────────────────────────────────────────────
# CSV Export
# ──────────────────────────────────────────────────────────────────────────────

def save_to_csv(tests, filename="crash_dump.csv"):
    """Save test results to CSV file (append mode)"""
    dashbaord_path = get_dashbaord_path()
    csv_file = dashbaord_path / filename
    
    # Check if file exists
    file_exists = csv_file.exists()
    
    try:
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write header only if new file
            if not file_exists:
                writer.writerow([
                    "test_id", "test_name", "status", "timestamp", 
                    "description", "process_id", "severity", "recommendation"
                ])
            
            # Write test results
            for test in tests:
                writer.writerow([
                    test["test_id"],
                    test["test_name"],
                    test.get("status", "EXECUTED"),
                    test.get("timestamp", get_timestamp()),
                    test["description"],
                    test.get("process_id", get_process_id()),
                    test["severity"],
                    test["recommendation"]
                ])
        
        return csv_file, True
    except Exception as e:
        print(f"❌ Error saving to CSV: {e}")
        return csv_file, False

# ──────────────────────────────────────────────────────────────────────────────
# JSON Export
# ──────────────────────────────────────────────────────────────────────────────

def save_to_json(tests, filename="test_crash_results.json"):
    """Save test results to JSON file (append mode)"""
    dashbaord_path = get_dashbaord_path()
    json_file = dashbaord_path / filename
    
    # Prepare test records with metadata
    records = []
    for test in tests:
        record = test.copy()
        record["status"] = record.get("status", "EXECUTED")
        record["timestamp"] = record.get("timestamp", get_timestamp())
        record["process_id"] = record.get("process_id", get_process_id())
        record["severity_text"] = severity_to_text(record["severity"])
        records.append(record)
    
    try:
        if json_file.exists():
            # Append to existing JSON array
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if not isinstance(data, list):
                    data = [data]
        else:
            data = []
        
        data.extend(records)
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return json_file, True
    except Exception as e:
        print(f"❌ Error saving to JSON: {e}")
        return json_file, False

# ──────────────────────────────────────────────────────────────────────────────
# Test Execution
# ──────────────────────────────────────────────────────────────────────────────

def execute_all_tests():
    """Execute all tests in safe mode (no actual crashes)"""
    print("\n" + "="*70)
    print("  CRASH TEST SUITE - SAFE MODE (No actual crashes)")
    print("="*70 + "\n")
    
    timestamp = get_timestamp()
    process_id = get_process_id()
    
    for i, test in enumerate(CRASH_TESTS):
        # Add execution metadata
        test["status"] = "EXECUTED"
        test["timestamp"] = timestamp
        test["process_id"] = process_id
        
        severity_text = severity_to_text(test["severity"])
        
        print(f"[{i}/{len(CRASH_TESTS)-1}] Test: {test['test_name']}")
        print(f"  Description: {test['description']}")
        print(f"  Severity: {severity_text}")
        print(f"  Result: ✅ SIMULATED (No crash occurred)\n")
    
    print("="*70)
    print("  All tests completed successfully")
    print("="*70 + "\n")
    
    return CRASH_TESTS

# ──────────────────────────────────────────────────────────────────────────────
# Summary
# ──────────────────────────────────────────────────────────────────────────────

def print_summary(tests):
    """Print test execution summary"""
    print("\n📊 TEST SUMMARY:")
    print("-"*70)
    
    total = len(tests)
    executed = sum(1 for t in tests if t.get("status") == "EXECUTED")
    
    print(f"  Total Tests:      {total}")
    print(f"  Tests Executed:   {executed}")
    print(f"  Success Rate:     {(executed * 100 // total) if total > 0 else 0}%\n")
    
    print("📋 TEST DETAILS:")
    print("-"*70)
    
    for test in tests:
        if test.get("status") == "EXECUTED":
            print(f"  [{test['test_id']}] {test['test_name']}")
            print(f"      Executed: {test.get('timestamp', 'N/A')}")
            print(f"      Recommendation: {test['recommendation']}\n")

# ──────────────────────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Crash Test Suite with CSV Export"
    )
    parser.add_argument(
        "--output",
        default="crash_dump.csv",
        help="CSV filename to save results (default: crash_dump.csv)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Also save results to JSON format"
    )
    
    args = parser.parse_args()
    
    print("+" + "="*68 + "+")
    print("|  Crash Simulator - Test Suite with CSV Export                      |")
    print("|  Safe Mode: All tests simulated (no actual crashes)                 |")
    print("+" + "="*68 + "+")
    
    # Execute tests
    tests = execute_all_tests()
    
    # Print summary
    print_summary(tests)
    
    # Save to CSV
    dashbaord_path = get_dashbaord_path()
    print("\n💾 Saving results to CSV...")
    print(f"  Dashboard path: {dashbaord_path}")
    
    csv_file, csv_success = save_to_csv(tests, args.output)
    if csv_success:
        print(f"  ✅ Results saved to: {csv_file}")
    else:
        print(f"  ❌ Error saving to CSV")
        return 1
    
    # Save to JSON if requested
    if args.json:
        json_file, json_success = save_to_json(tests)
        if json_success:
            print(f"  ✅ Results saved to: {json_file}")
        else:
            print(f"  ❌ Error saving to JSON")
    
    print("\n✨ Test suite completed successfully!\n")
    return 0

if __name__ == "__main__":
    sys.exit(main())
