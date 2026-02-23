# Error Handling

Best practices for robust error handling, recovery, and user feedback.

## Must

- **Must** handle all error conditions explicitly
- **Must** provide meaningful error messages with context
- **Must** log errors with sufficient detail for debugging
- **Must** use language-specific error handling idioms (exceptions, Result types, etc.)
- **Must** validate inputs at system boundaries
- **Must** fail fast when preconditions aren't met
- **Must** clean up resources in error paths (RAII, try-finally, defer, etc.)
- **Must** distinguish between recoverable and non-recoverable errors

## Never

- **Never** swallow errors silently without logging
- **Never** use exceptions for control flow
- **Never** expose internal error details to end users
- **Never** return null/undefined when an error occurred
- **Never** use generic error messages like "Error occurred"
- **Never** let resources leak on error paths
- **Never** mix error handling strategies in the same codebase

## Checklist

Before merging error handling code, verify:

- [ ] All error paths are handled explicitly
- [ ] Error messages include actionable information
- [ ] Errors are logged at appropriate levels (debug, info, warn, error)
- [ ] Resources are properly cleaned up on all paths
- [ ] Error types distinguish between different failure modes
- [ ] User-facing errors are friendly and don't leak internals
- [ ] Retry logic implemented where appropriate
- [ ] Error handling tested with unit tests
- [ ] Timeouts and circuit breakers considered for external calls
- [ ] Documentation includes possible errors and how to handle them
