# Testing

Comprehensive testing strategies to ensure code correctness and prevent regressions.

## Must

- **Must** write tests for all new functionality
- **Must** achieve meaningful code coverage (not just high percentages)
- **Must** test edge cases and error conditions
- **Must** use appropriate test types (unit, integration, e2e)
- **Must** keep tests fast, isolated, and deterministic
- **Must** follow AAA pattern: Arrange, Act, Assert
- **Must** use descriptive test names that explain what's being tested
- **Must** test behavior, not implementation details

## Never

- **Never** commit code that breaks existing tests
- **Never** skip tests to make CI green
- **Never** write tests that depend on external services without mocks
- **Never** use random data without seed control
- **Never** let tests share mutable state
- **Never** write flaky tests that pass/fail randomly
- **Never** test private implementation details

## Checklist

Before merging code with tests, verify:

- [ ] All new functionality has corresponding tests
- [ ] Tests cover both happy path and error cases
- [ ] Edge cases and boundary conditions tested
- [ ] Tests are isolated and don't depend on each other
- [ ] Tests run quickly (unit tests < 1s, integration < 10s)
- [ ] Test names clearly describe what's being verified
- [ ] Mocks/stubs used appropriately for dependencies
- [ ] Tests use meaningful assertions with clear failure messages
- [ ] No test-specific code polluting production code
- [ ] All tests pass locally and in CI
