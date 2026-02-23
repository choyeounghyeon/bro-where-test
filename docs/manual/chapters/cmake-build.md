# CMake Build Practices

Guidelines for CMake-based build systems and project configuration.

## Must

- **Must** use modern CMake (3.15+) features
- **Must** define targets with clear visibility (PUBLIC, PRIVATE, INTERFACE)
- **Must** use target_link_libraries for dependency propagation
- **Must** support out-of-source builds
- **Must** use generator expressions where appropriate
- **Must** provide install targets
- **Must** version your project properly
- **Must** document required CMake version and dependencies

## Never

- **Never** use file(GLOB) for source files
- **Never** modify CMAKE_CXX_FLAGS directly (use target properties)
- **Never** hardcode paths or absolute paths
- **Never** mix legacy and modern CMake commands
- **Never** use include_directories globally
- **Never** skip testing CMake configuration on clean builds
- **Never** forget to export targets for downstream projects

## Checklist

Before merging CMake changes, verify:

- [ ] Modern CMake patterns used (target-based)
- [ ] Clean build works: cmake -S . -B build && cmake --build build
- [ ] Out-of-source build tested
- [ ] All dependencies properly linked with target_link_libraries
- [ ] Include directories set per-target, not globally
- [ ] Install targets work correctly
- [ ] Configuration works on multiple platforms (if applicable)
- [ ] No warnings during CMake configuration
- [ ] Generated build files are in .gitignore
- [ ] Documentation updated with build instructions
