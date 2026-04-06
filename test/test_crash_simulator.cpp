#include "CoreDump.hpp"
#include "Platform.hpp"
#include <csignal>
#include <cstdlib>
#include <iostream>

#ifdef _WIN32
#include <windows.h>
#endif

// Helper function to get temp file path
std::string GetTempFilePath(const std::string& filename) {
#ifdef _WIN32
    // Save to dashbaord folder relative to project root
    char exePath[MAX_PATH];
    if (GetModuleFileNameA(NULL, exePath, MAX_PATH)) {
        std::string exeDir = exePath;
        // Go up two levels: from build\Debug to project root
        size_t lastSlash = exeDir.find_last_of("\\/");
        if (lastSlash != std::string::npos) {
            std::string buildDir = exeDir.substr(0, lastSlash);
            lastSlash = buildDir.find_last_of("\\/");
            if (lastSlash != std::string::npos) {
                std::string projectRoot = buildDir.substr(0, lastSlash);
                return projectRoot + "\\dashbaord\\" + filename;
            }
        }
    }
    return filename; // fallback
#else
    return "/tmp/" + filename;
#endif
}

void HandlePreviousCrash() {
    const CoreDumpData* dump = CoreDumpManager::Instance().Get();
    if (!dump) return;

    std::cout << "\n=== PREVIOUS CRASH DETECTED ===\n";
    std::cout << "  Date      : " << dump->date_time             << '\n';
    std::cout << "  File      : " << dump->file_name << ':' << dump->line_number << '\n';
    std::cout << "  Function  : " << dump->function_name         << '\n';
    std::cout << "  Cause     : " << dump->analysis.probable_cause << '\n';
    std::cout << "  Severity  : " << dump->analysis.severity       << '\n';
    std::cout << "  Confidence: " << dump->analysis.confidence_score << "%\n";
    std::cout << "================================\n\n";

#ifdef ENABLE_JSON_EXPORT
    std::string jsonPath = GetTempFilePath("last_crash.json");
    CoreDumpManager::Instance().ExportTo(ExportFormat::JSON, jsonPath.c_str());
    std::cout << "[CoreDump] JSON exported to " << jsonPath << "\n";
#endif
#ifdef ENABLE_CSV_EXPORT
    std::string csvPath = GetTempFilePath("last_crash.csv");
    CoreDumpManager::Instance().ExportTo(ExportFormat::CSV, csvPath.c_str());
    std::cout << "[CoreDump] CSV  exported to " << csvPath << "\n";
#endif

    CoreDumpManager::Instance().Reset();   // clear for next run
}

// ─── Signal handler ──────────────────────────────────────────────────────────
void SignalHandler(int signum) {
    FaultType type = FaultType::Unknown;
    switch (signum) {
        case SIGSEGV: type = FaultType::SegmentationFault;  break;
        case SIGABRT: type = FaultType::AbortSignal;         break;
        case SIGFPE:  type = FaultType::HardwareException;   break;
        default:      break;
    }

    CoreDumpManager::Instance().Store(nullptr, __FILE__, __LINE__,
                                      static_cast<uint32_t>(signum), type);

#ifdef ENABLE_JSON_EXPORT
    std::string jsonPath = GetTempFilePath("crash_dump.json");
    CoreDumpManager::Instance().ExportTo(ExportFormat::JSON, jsonPath.c_str());
#endif
#ifdef ENABLE_CSV_EXPORT
    std::string csvPath = GetTempFilePath("crash_dump.csv");
    CoreDumpManager::Instance().ExportTo(ExportFormat::CSV, csvPath.c_str());
#endif

    std::cerr << "[CoreDump] Signal " << signum << " captured and saved.\n";
    std::exit(1);
}

// ─── Call chain that leads to a crash ────────────────────────────────────────
static void Call3() {
#ifdef HARD_FAULT_TEST
    // Divide-by-zero → SIGFPE
    volatile int zero = 0;
    volatile int result = 1 / zero;
    (void)result;
#else
    std::cerr << "ASSERTION FAILED: " << __FILE__ << ":" << __LINE__ << "\n";
    std::raise(SIGABRT);
#endif
}

static void Call2() { Call3(); }
static void Call1() { Call2(); }

// ─── Additional crash types ──────────────────────────────────────────────────
static void TriggerNullPointerDereference() {
    std::cerr << "\nTest 1: Null Pointer Dereference\n";
    int* ptr = nullptr;
    *ptr = 42;  // Null pointer dereference → SIGSEGV
}

static void TriggerStackOverflow() {
    std::cerr << "\nTest 2: Stack Overflow via Recursion\n";
    volatile char buffer[1024];  // Large stack frame
    buffer[0] = 1;  // Use to avoid optimization
    TriggerStackOverflow();
}

static void TriggerInvalidMemoryAccess() {
    std::cerr << "\nTest 3: Invalid Memory Access\n";
    int* ptr = (int*)0xDEADBEEF;  // Invalid address
    *ptr = 123;
}

static void TriggerArrayBufferOverflow() {
    std::cerr << "\nTest 4: Buffer Overflow\n";
    int buffer[4];
    for (int i = 0; i < 100; ++i) {
        buffer[i] = i;  // Write beyond bounds
    }
}

static void TriggerDoubleFree() {
    std::cerr << "\nTest 5: Double Free\n";
    int* ptr = new int(42);
    delete ptr;
    delete ptr;  // Double delete
}

#ifdef _WIN32
// Windows-specific crash using SEH
// To disable Windows-specific crashes for Linux-only builds, comment out this section
static void TriggerWindowsException() {
    __try {
        RaiseException(EXCEPTION_ACCESS_VIOLATION, 0, 0, NULL);
    } __except(EXCEPTION_EXECUTE_HANDLER) {
        // This won't be reached as RaiseException doesn't return
    }
}
#endif

// ─── Entry point for the crash test ─────────────────────────────────────────
void TriggerTestCrash(int crashType, bool safeMode) {
    if (safeMode) {
        // Safe mode: simulate crash without actually crashing
        FaultType type = FaultType::Unknown;
        std::string description;
        
        switch (crashType) {
            case 0: type = FaultType::AbortSignal; description = "Abort Signal"; break;
            case 1: type = FaultType::SegmentationFault; description = "Null Pointer Dereference"; break;
            case 2: type = FaultType::HardwareException; description = "Stack Overflow"; break;
            case 3: type = FaultType::SegmentationFault; description = "Invalid Memory Access"; break;
            case 4: type = FaultType::SoftwareAssertion; description = "Buffer Overflow"; break;
            case 5: type = FaultType::SegmentationFault; description = "Double Free"; break;
#ifdef _WIN32
            case 6: type = FaultType::Unknown; description = "Windows Exception"; break;
#endif
            default: type = FaultType::AbortSignal; description = "Unknown"; break;
        }

        CoreDumpManager::Instance().Store(nullptr, __FILE__, __LINE__,
                                          static_cast<uint32_t>(crashType), type);

#ifdef ENABLE_JSON_EXPORT
        std::string jsonPath = GetTempFilePath("crash_dump.json");
        CoreDumpManager::Instance().ExportTo(ExportFormat::JSON, jsonPath.c_str());
        std::cout << "[Test " << crashType << "] " << description << " - JSON appended\n";
#endif
#ifdef ENABLE_CSV_EXPORT
        std::string csvPath = GetTempFilePath("crash_dump.csv");
        CoreDumpManager::Instance().ExportTo(ExportFormat::CSV, csvPath.c_str());
        std::cout << "[Test " << crashType << "] " << description << " - CSV appended\n";
#endif
        return; // Don't actually crash
    }

    // Normal crash mode
    switch (crashType) {
        case 0:
            std::cout << "\nTest 0: Abort Signal\n";
            Call1();
            break;
        case 1:
            TriggerNullPointerDereference();
            break;
        case 2:
            TriggerStackOverflow();
            break;
        case 3:
            TriggerInvalidMemoryAccess();
            break;
        case 4:
            TriggerArrayBufferOverflow();
            break;
        case 5:
            TriggerDoubleFree();
            break;
#ifdef _WIN32
        case 6:
            TriggerWindowsException();
            break;
#endif
        default:
            Call1();
            break;
    }
}

// ─── Main function for standalone execution ──────────────────────────────────
int main(int argc, char* argv[]) {
    std::cout << "Crash Simulator - Test Runner\n";
    std::cout << "Usage: " << argv[0] << " [test_type] [safe]\n";
    std::cout << "  test_type: 0-6 (default: 0)\n";
    std::cout << "  safe: 'safe' for simulation mode\n\n";

    int crashType = 0;
    bool safeMode = false;

    if (argc > 1) {
        crashType = std::atoi(argv[1]);
    }

    if (argc > 2 && std::string(argv[2]) == "safe") {
        safeMode = true;
    }

    std::cout << "Running test " << crashType;
    if (safeMode) {
        std::cout << " in SAFE mode (no actual crash)\n";
    } else {
        std::cout << " in CRASH mode\n";
    }
    std::cout << std::endl;

    TriggerTestCrash(crashType, safeMode);

    if (safeMode) {
        std::cout << "Test completed successfully (safe mode)\n";
        return 0;
    } else {
        std::cout << "Test triggered crash - this should not be reached\n";
        return 1;
    }
}
