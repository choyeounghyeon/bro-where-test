# Observability

Guidelines for logging, monitoring, tracing, and debugging in production systems.

## Must

- **Must** use structured logging with consistent log levels
- **Must** include correlation IDs for request tracing
- **Must** log important state transitions and business events
- **Must** expose health check endpoints
- **Must** instrument critical paths with metrics
- **Must** use appropriate log levels (DEBUG, INFO, WARN, ERROR)
- **Must** make systems debuggable in production
- **Must** include enough context in logs for troubleshooting

## Never

- **Never** log sensitive information (passwords, tokens, PII)
- **Never** use print/console.log in production code
- **Never** log in tight loops without sampling
- **Never** leave debug logging enabled in production
- **Never** ignore monitoring alerts
- **Never** deploy without observability instrumentation
- **Never** make logs only readable by one person/tool

## Checklist

Before merging observability changes, verify:

- [ ] Structured logging used with appropriate log levels
- [ ] No sensitive data in logs (passwords, tokens, keys)
- [ ] Correlation IDs propagated across service boundaries
- [ ] Important operations emit metrics (latency, error rate, throughput)
- [ ] Health check endpoint returns meaningful status
- [ ] Errors logged with stack traces and context
- [ ] Log volume is reasonable (not overwhelming)
- [ ] Distributed tracing spans created for async operations
- [ ] Dashboards and alerts configured for new metrics
- [ ] Runbooks updated with new debugging procedures
