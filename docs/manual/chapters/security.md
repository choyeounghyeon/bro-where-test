# Security

Security best practices and vulnerability prevention guidelines.

## Must

- **Must** validate and sanitize all external inputs
- **Must** use parameterized queries for database access
- **Must** encrypt sensitive data at rest and in transit
- **Must** follow principle of least privilege
- **Must** keep dependencies up to date and scan for vulnerabilities
- **Must** use secure random number generation for security-critical operations
- **Must** implement proper authentication and authorization
- **Must** log security-relevant events for audit trails

## Never

- **Never** commit secrets, API keys, or credentials to version control
- **Never** trust user input without validation
- **Never** use hardcoded passwords or encryption keys
- **Never** expose sensitive information in error messages or logs
- **Never** use deprecated or insecure cryptographic algorithms
- **Never** disable security features for convenience
- **Never** store passwords in plain text

## Checklist

Before merging security-sensitive code, verify:

- [ ] All inputs validated and sanitized
- [ ] SQL injection prevented with parameterized queries
- [ ] XSS prevented with proper output encoding
- [ ] CSRF protection implemented for state-changing operations
- [ ] Authentication and authorization properly enforced
- [ ] Sensitive data encrypted using approved algorithms
- [ ] No secrets in code or configuration files
- [ ] Dependencies scanned for known vulnerabilities
- [ ] Security tests cover attack scenarios
- [ ] Logging excludes sensitive information (passwords, tokens, PII)
