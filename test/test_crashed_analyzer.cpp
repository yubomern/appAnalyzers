/*
 * test_crashed.cpp - Automated Crash Test Suite with CSV Export
 * Runs all crash tests in safe mode and saves results to CSV
 * 
 * Usage: 
 *   g++ -std=c++17 test_crashed.cpp -o test_runner
 *   ./test_runner
 */

#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <ctime>
#include <cstdlib>

#ifdef _WIN32
#include <windows.h>
#else
#include <sys/types.h>
#include <unistd.h>
#endif

// ─── Crash Test Data Structure ───────────────────────────────────────────────
struct CrashTestResult {
    int test_id;
    std::string test_name;
    std::string status;
    std::string timestamp;
    std::string description;
    long process_id;
    int severity;  // 1=LOW, 2=MEDIUM, 3=HIGH, 4=CRITICAL
    std::string recommendation;
};

// ─── Test Definitions ────────────────────────────────────────────────────────
std::vector<CrashTestResult> crash_tests = {
    {
        0,
        "Abort Signal",
        "CONFIGURED",
        "",
        "Simulates std::abort() - abnormal program termination",
        0,
        3,  // HIGH
        "Check for unhandled exceptions or resource leaks"
    },
    {
        1,
        "Null Pointer Dereference",
        "CONFIGURED",
        "",
        "Attempts to dereference a nullptr - causes SIGSEGV",
        0,
        4,  // CRITICAL
        "Validate all pointer dereferences before access"
    },
    {
        2,
        "Stack Overflow",
        "CONFIGURED",
        "",
        "Infinite recursion causing stack exhaustion",
        0,
        4,  // CRITICAL
        "Add recursion depth limit or increase ulimit -s"
    },
    {
        3,
        "Invalid Memory Access",
        "CONFIGURED",
        "",
        "Access to invalid memory address 0xDEADBEEF",
        0,
        4,  // CRITICAL
        "Validate memory access bounds and permissions"
    },
    {
        4,
        "Buffer Overflow",
        "CONFIGURED",
        "",
        "Writing beyond allocated buffer bounds",
        0,
        4,  // CRITICAL
        "Use bounds-checked functions or std::array"
    },
    {
        5,
        "Double Free",
        "CONFIGURED",
        "",
        "Deleting an already-deleted pointer",
        0,
        3,  // HIGH
        "Track pointer ownership and use smart pointers"
    }
};

// ─── Platform Helpers ────────────────────────────────────────────────────────
std::string get_timestamp() {
    time_t now = time(nullptr);
    char buf[100];
    strftime(buf, sizeof(buf), "%Y-%m-%d %H:%M:%S", localtime(&now));
    return std::string(buf);
}

long get_process_id() {
#ifdef _WIN32
    return static_cast<long>(GetCurrentProcessId());
#else
    return static_cast<long>(getpid());
#endif
}

std::string get_dashbaord_path() {
#ifdef _WIN32
    char exePath[MAX_PATH];
    if (GetModuleFileNameA(NULL, exePath, MAX_PATH)) {
        std::string path = exePath;
        size_t lastSlash = path.find_last_of("\\/");
        if (lastSlash != std::string::npos) {
            std::string buildDir = path.substr(0, lastSlash);
            lastSlash = buildDir.find_last_of("\\/");
            if (lastSlash != std::string::npos) {
                std::string projectRoot = buildDir.substr(0, lastSlash);
                return projectRoot + "\\dashbaord";
            }
        }
    }
    return ".";
#else
    return "/tmp";
#endif
}

// ─── CSV Export ──────────────────────────────────────────────────────────────
bool save_tests_to_csv(const std::string& filename) {
    std::string dashbaord_path = get_dashbaord_path();
    std::string csv_file = dashbaord_path + "/" + filename;

    // Check if file exists
    std::ifstream check(csv_file);
    bool file_exists = check.good();
    check.close();

    std::ofstream csv(csv_file, std::ios::app);
    if (!csv.is_open()) {
        std::cerr << "Error: Cannot open " << csv_file << " for writing\n";
        return false;
    }

    // Write header only if new file
    if (!file_exists) {
        csv << "test_id,test_name,status,timestamp,description,process_id,"
            << "severity,recommendation\n";
    }

    // Write test results
    for (auto& test : crash_tests) {
        if (test.status == "EXECUTED") {
            csv << test.test_id << ","
                << test.test_name << ","
                << test.status << ","
                << test.timestamp << ","
                << "\"" << test.description << "\","
                << test.process_id << ","
                << test.severity << ","
                << "\"" << test.recommendation << "\"\n";
        }
    }

    csv.close();
    return true;
}

// ─── Test Executor ───────────────────────────────────────────────────────────
void execute_all_tests() {
    std::cout << "\n" << std::string(70, '=') << "\n";
    std::cout << "  CRASH TEST SUITE - SAFE MODE (No actual crashes)\n";
    std::cout << std::string(70, '=') << "\n\n";

    for (size_t i = 0; i < crash_tests.size(); ++i) {
        auto& test = crash_tests[i];

        std::cout << "[" << i << "/" << (crash_tests.size() - 1) << "] "
                  << "Test: " << test.test_name << "\n";
        std::cout << "  Description: " << test.description << "\n";
        std::cout << "  Severity: ";

        switch (test.severity) {
            case 1: std::cout << "LOW\n"; break;
            case 2: std::cout << "MEDIUM\n"; break;
            case 3: std::cout << "HIGH\n"; break;
            case 4: std::cout << "CRITICAL\n"; break;
            default: std::cout << "UNKNOWN\n"; break;
        }

        // Update test with current data
        test.timestamp = get_timestamp();
        test.process_id = get_process_id();
        test.status = "EXECUTED";

        // Simulate test execution
        std::cout << "  Result: ✅ SIMULATED (No crash occurred)\n\n";
    }

    std::cout << std::string(70, '=') << "\n";
    std::cout << "  All tests completed successfully\n";
    std::cout << std::string(70, '=') << "\n\n";
}

// ─── Report Generator ────────────────────────────────────────────────────────
void print_summary() {
    std::cout << "\n📊 TEST SUMMARY:\n";
    std::cout << std::string(70, '-') << "\n";

    int total = crash_tests.size();
    int executed = 0;

    for (const auto& test : crash_tests) {
        if (test.status == "EXECUTED") {
            executed++;
        }
    }

    std::cout << "  Total Tests:      " << total << "\n";
    std::cout << "  Tests Executed:   " << executed << "\n";
    std::cout << "  Success Rate:     " << (executed * 100 / total) << "%\n\n";

    std::cout << "📋 TEST DETAILS:\n";
    std::cout << std::string(70, '-') << "\n";

    for (const auto& test : crash_tests) {
        if (test.status == "EXECUTED") {
            std::cout << "  [" << test.test_id << "] " << test.test_name << "\n";
            std::cout << "      Executed: " << test.timestamp << "\n";
            std::cout << "      Recommendation: " << test.recommendation << "\n\n";
        }
    }
}

// ─── Main ────────────────────────────────────────────────────────────────────
int main(int argc, char* argv[]) {
    std::cout << "╔════════════════════════════════════════════════════════════════════╗\n";
    std::cout << "║  Crash Simulator - Test Suite with CSV Export                      ║\n";
    std::cout << "║  Safe Mode: All tests simulated (no actual crashes)                 ║\n";
    std::cout << "╚════════════════════════════════════════════════════════════════════╝\n";

    // Execute all tests
    execute_all_tests();

    // Print summary
    print_summary();

    // Save to CSV
    std::string dashbaord_path = get_dashbaord_path();
    std::cout << "\n💾 Saving results to CSV...\n";
    std::cout << "  Dashboard path: " << dashbaord_path << "\n";

    if (save_tests_to_csv("test_crash_results.csv")) {
        std::cout << "  ✅ Results saved to: " << dashbaord_path << "/test_crash_results.csv\n";
    } else {
        std::cerr << "  ❌ Error saving results\n";
        return 1;
    }

    if (save_tests_to_csv("crash.csv")) {
        std::cout << "  ✅ Results appended to: " << dashbaord_path << "/crash.csv\n";
    }

    std::cout << "\n✨ Test suite completed successfully!\n\n";

    return 0;
}
