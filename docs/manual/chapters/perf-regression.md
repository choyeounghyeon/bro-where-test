# Performance Regression

Guidelines for maintaining and improving system performance.

## Must

- **Must** benchmark performance-sensitive code paths
- **Must** establish baseline metrics before optimization
- **Must** measure actual performance, don't rely on intuition
- **Must** profile before optimizing to find real bottlenecks
- **Must** test performance changes under realistic load
- **Must** document performance characteristics and trade-offs
- **Must** use appropriate data structures and algorithms
- **Must** consider Big-O complexity for scaling behavior

## Never

- **Never** optimize prematurely without measurements
- **Never** sacrifice code clarity for micro-optimizations
- **Never** ignore memory consumption and allocation patterns
- **Never** skip load testing for critical paths
- **Never** merge performance changes without benchmark results
- **Never** assume performance without measuring
- **Never** let performance regressions slip into production

## Checklist

Before merging performance-sensitive changes, verify:

- [ ] Baseline benchmarks captured before changes
- [ ] After-change benchmarks show improvement or no regression
- [ ] Benchmark methodology is sound and reproducible
- [ ] Performance tested under realistic conditions
- [ ] Memory usage profiled and documented
- [ ] Algorithmic complexity analyzed (Big-O)
- [ ] Performance impact quantified (%, ms, ops/sec)
- [ ] Trade-offs documented (speed vs memory, simplicity vs performance)
- [ ] Regression tests added to prevent future performance issues
- [ ] Benchmark results included in PR verification section
