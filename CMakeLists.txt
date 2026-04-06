cmake_minimum_required(VERSION 3.14)
project(CoreDumpPFE VERSION 2.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# ─── Sources ──────────────────────────────────────────────────────────────────
set(SOURCES
    src/main.cpp
    src/CoreDump.cpp
    src/SystemMetrics.cpp
)

add_executable(CoreDumpApp ${SOURCES})

target_include_directories(CoreDumpApp PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/inc)

# ─── Test Crashed Executable (CSV Export) ─────────────────────────────────────
add_executable(test_crash_simulator test/test_crash_simulator.cpp src/CoreDump.cpp src/SystemMetrics.cpp)
add_executable(test_crashed_analyzer test/test_crashed_analyzer.cpp)

# Add include directories for test executables
target_include_directories(test_crash_simulator PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/inc)
target_include_directories(test_crashed_analyzer PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/inc)

target_compile_options(test_crashed_analyzer PRIVATE
    $<$<CXX_COMPILER_ID:MSVC>:/Wall>
    $<$<NOT:$<CXX_COMPILER_ID:MSVC>>:-Wall -Wextra -Wpedantic>
)

target_compile_options(test_crash_simulator PRIVATE
    $<$<CXX_COMPILER_ID:MSVC>:/Wall>
    $<$<NOT:$<CXX_COMPILER_ID:MSVC>>:-Wall -Wextra -Wpedantic>
)

if(WIN32)
    target_compile_definitions(test_crashed_analyzer PRIVATE PLATFORM_WINDOWS _CRT_SECURE_NO_WARNINGS)
    target_compile_definitions(test_crash_simulator PRIVATE PLATFORM_WINDOWS _CRT_SECURE_NO_WARNINGS)
elseif(UNIX AND NOT APPLE)
    target_compile_definitions(test_crashed_analyzer PRIVATE PLATFORM_LINUX)
    target_link_libraries(test_crashed_analyzer PRIVATE stdc++fs)
    target_compile_definitions(test_crash_simulator PRIVATE PLATFORM_LINUX)
    target_link_libraries(test_crash_simulator PRIVATE stdc++fs)
endif()

# ─── Platform-specific settings ───────────────────────────────────────────────
if(WIN32)
    target_compile_definitions(CoreDumpApp PRIVATE PLATFORM_WINDOWS _CRT_SECURE_NO_WARNINGS)
    # No special link libraries needed for basic Windows functionality
elseif(UNIX AND NOT APPLE)
    target_compile_definitions(CoreDumpApp PRIVATE PLATFORM_LINUX)
    target_link_libraries(CoreDumpApp PRIVATE pthread dl)

    target_compile_options(CoreDumpApp PRIVATE
        -Wall -Wextra -Wpedantic
        $<$<CONFIG:Debug>:-g -O0 -rdynamic>
        $<$<CONFIG:Release>:-O2>
    )
else()
    message(FATAL_ERROR "Unsupported platform. Only Windows and Linux are supported.")
endif()

# ─── Optional feature flags ───────────────────────────────────────────────────
option(ENABLE_HARD_FAULT_TEST "Trigger divide-by-zero instead of SIGABRT" OFF)
if(ENABLE_HARD_FAULT_TEST)
    target_compile_definitions(CoreDumpApp PRIVATE HARD_FAULT_TEST)
endif()
