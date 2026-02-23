<!-- 
PR Quality Gate Template
This template ensures high-quality pull requests with clear context, planning, and verification.
All sections are required. Follow the philosophy: "No Plan, No Merge" and "Bench or it didn't happen"
-->

## Plan
<!-- 
Describe WHAT you're changing and WHY.
Minimum 100 characters required.
Be specific about the approach and trade-offs considered.
-->



## Context
<!--
Provide BACKGROUND information. Why is this change needed?
What problem does it solve? What's the bigger picture?
Minimum 100 characters required.
Link related issues, discussions, or prior PRs.
-->



## Checklist
<!--
List ALL changes and verification steps.
Minimum 3 items required.
Use [x] to mark completed items.
-->

- [ ] 
- [ ] 
- [ ] 


## Manuals Referenced
<!--
Reference at least 2 manual chapters that guided this work.
Format: [Chapter Name](docs/manual/chapters/chapter-name.md)
Available chapters: architecture, error-handling, testing, security, observability, 
perf-regression, lang-cpp, lang-js-ts, lang-python, cmake-build
-->

- [Manual Chapter 1](docs/manual/chapters/XXX.md)
- [Manual Chapter 2](docs/manual/chapters/YYY.md)


## Verification
<!--
PROVE your changes work. This section is critical.
Include specific commands, test results, benchmarks, or screenshots.

For code changes, include appropriate verification:
- C++/MLIR: ctest, lit tests, or FileCheck results
- CMake: Show cmake configuration command and output
- JavaScript/TypeScript: npm/pnpm/yarn test results  
- Python: pytest or python -m unittest results
- Performance-sensitive: Benchmark results showing no regression

"Bench or it didn't happen" - Show metrics for performance-related changes.
-->

### Test Results
```
# Paste test output here
```

### Build Verification
```
# Show build commands and output
```

### Performance Impact
```
# For perf-sensitive changes: show before/after benchmarks
```
