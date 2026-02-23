# Architecture

Guidelines for system design, component structure, and architectural decisions.

## Must

- **Must** document architectural decisions (ADRs) for significant design choices
- **Must** keep components loosely coupled with clear interfaces
- **Must** follow separation of concerns - each component has a single responsibility
- **Must** design for testability from the start
- **Must** consider scalability and future extension points
- **Must** define clear module boundaries and dependencies
- **Must** use established design patterns appropriately
- **Must** document API contracts and data models

## Never

- **Never** create circular dependencies between modules
- **Never** expose internal implementation details through public APIs
- **Never** hard-code configuration or environment-specific values
- **Never** mix business logic with infrastructure concerns
- **Never** create God objects or modules that do everything
- **Never** skip documentation for public interfaces
- **Never** introduce breaking changes without migration path

## Checklist

Before merging architecture changes, verify:

- [ ] Architecture Decision Record (ADR) created for significant changes
- [ ] Component interfaces are well-defined and documented
- [ ] Dependencies are explicit and justified
- [ ] Module boundaries respect separation of concerns
- [ ] Design supports testing at multiple levels
- [ ] Scalability implications have been considered
- [ ] Impact on existing architecture is documented
- [ ] Migration path defined for breaking changes
- [ ] Diagrams updated if component structure changed
- [ ] Security boundaries properly enforced
