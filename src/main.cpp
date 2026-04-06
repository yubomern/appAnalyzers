#include "CoreDump.hpp"
#include "Platform.hpp"
#include <csignal>
#include <cstring>
#include <iostream>
#include <thread>
#include <chrono>
#include <cstdlib>

// Declared in test_crash.cpp
extern void SignalHandler(int signum);
extern void TriggerTestCrash(int crashType, bool safeMode);
extern void HandlePreviousCrash();

int main(int argc, char* argv[]) {
    // Install signal handlers
    PlatformInstallSignal(SIGSEGV, SignalHandler);
    PlatformInstallSignal(SIGABRT, SignalHandler);
    PlatformInstallSignal(SIGFPE,  SignalHandler);

    // Check if there is a crash report from a previous run
    HandlePreviousCrash();

    const bool testMode = (argc > 1 && std::strcmp(argv[1], "--test") == 0);
    if (testMode) {
        bool safeMode = (argc > 2 && std::strcmp(argv[2], "safe") == 0);
        bool allTests = (argc > 2 && std::strcmp(argv[2], "all") == 0);
        
        if (safeMode || allTests) {
            // Safe/All mode: run all tests, collecting data
            std::cout << "\n" << std::string(60, '=') << "\n";
            std::cout << "  RUNNING ALL CRASH TESTS (" << (safeMode ? "SAFE MODE" : "CRASH MODE") << ")\n";
            std::cout << std::string(60, '=') << "\n\n";
            
            int numTests = 7;
#ifndef _WIN32
            numTests = 6;  // Skip Windows-specific test on Linux
#endif
            
            for (int crashType = 0; crashType < numTests; ++crashType) {
                std::cout << "\n[" << crashType << "/" << (numTests-1) << "] Executing crash test type " << crashType << "...\n";
                TriggerTestCrash(crashType, safeMode);
                if (!safeMode) break;  // Will crash on first test in crash mode
                PlatformSleepMs(200);
            }
            
            if (safeMode) {
                std::cout << "\n" << std::string(60, '=') << "\n";
                std::cout << "  ✅ All crash tests completed and appended to files\n";
                std::cout << std::string(60, '=') << "\n\n";
            }
        } else {
            int crashType = 0;
            if (argc > 2) {
                crashType = std::atoi(argv[2]);
            }
            std::cout << "TEST MODE: intentional crash (type " << crashType << ") in 2 s...\n";
            PlatformSleepMs(2000);
            TriggerTestCrash(crashType, false);   // normal crash mode
        }
    }

    std::cout << "Application running normally. Press Ctrl+C to quit.\n";
    while (true) {
        PlatformSleepMs(1000);
    }

    return 0;
}
