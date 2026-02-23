# C++ Best Practices

Guidelines for writing safe, efficient, and maintainable C++ code.

## Must

- **Must** use RAII for resource management
- **Must** prefer smart pointers over raw pointers
- **Must** use const correctness everywhere
- **Must** follow the Rule of Zero, Three, or Five
- **Must** use modern C++ features (C++11/14/17/20)
- **Must** initialize all variables
- **Must** use nullptr instead of NULL
- **Must** leverage STL algorithms and containers

## Never

- **Never** use manual new/delete when smart pointers are available
- **Never** return raw pointers to heap-allocated objects
- **Never** use C-style casts (use static_cast, etc.)
- **Never** ignore compiler warnings
- **Never** use raw arrays when std::vector or std::array can be used
- **Never** create owning raw pointers
- **Never** use goto statements

## Checklist

Before merging C++ code, verify:

- [ ] All resources managed with RAII
- [ ] Smart pointers used appropriately (unique_ptr, shared_ptr)
- [ ] No raw new/delete in modern code paths
- [ ] const correctness applied to all member functions
- [ ] Move semantics used where appropriate
- [ ] Tests include valgrind or AddressSanitizer runs
- [ ] Compiler warnings resolved (-Wall -Wextra)
- [ ] Headers use include guards or #pragma once
- [ ] ctest or lit tests pass for all changes
- [ ] FileCheck used for compiler output verification
