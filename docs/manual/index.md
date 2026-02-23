# Development Manual

Welcome to the Development Manual for high-quality software delivery. This manual provides guidelines, best practices, and checklists to ensure code quality, security, and maintainability.

## Philosophy

**"No Plan, No Merge"** - Every change must have clear planning and context.

**"Bench or it didn't happen"** - Performance claims require proof through benchmarks.

**Small PRs are encouraged** - Smaller, focused changes are easier to review, test, and merge safely.

## Manual Chapters

### Core Practices
- [Architecture](chapters/architecture.md) - System design and architectural patterns
- [Error Handling](chapters/error-handling.md) - Robust error management practices
- [Testing](chapters/testing.md) - Comprehensive testing strategies
- [Security](chapters/security.md) - Security best practices and vulnerability prevention

### Operations & Performance
- [Observability](chapters/observability.md) - Logging, monitoring, and debugging
- [Performance Regression](chapters/perf-regression.md) - Performance testing and optimization

### Language-Specific Guides
- [C++](chapters/lang-cpp.md) - C++ best practices and patterns
- [JavaScript/TypeScript](chapters/lang-js-ts.md) - Modern JavaScript/TypeScript guidelines
- [Python](chapters/lang-python.md) - Python coding standards

### Build Systems
- [CMake Build](chapters/cmake-build.md) - CMake configuration and build practices

## How to Use This Manual

1. **Before Starting Work**: Review relevant chapters for your change area
2. **During Development**: Follow the Must/Never guidelines and use checklists
3. **In PR Description**: Reference at least 2 manual chapters that guided your work
4. **During Review**: Use chapter checklists to verify completeness

## Contributing to the Manual

The manual is living documentation. If you discover new patterns or anti-patterns, contribute back by updating the relevant chapters.
