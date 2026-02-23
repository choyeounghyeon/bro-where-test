# JavaScript/TypeScript Best Practices

Guidelines for writing robust JavaScript and TypeScript code.

## Must

- **Must** use TypeScript for type safety
- **Must** enable strict mode in TypeScript
- **Must** handle async operations with async/await or Promises
- **Must** use ESLint and Prettier for code consistency
- **Must** leverage modern ES6+ features
- **Must** validate external data with schemas (Zod, Joi, etc.)
- **Must** use immutable data patterns where appropriate
- **Must** document public APIs with JSDoc/TSDoc

## Never

- **Never** use var, always use const or let
- **Never** use any type without justification
- **Never** ignore TypeScript errors
- **Never** mutate parameters or shared state unexpectedly
- **Never** use == instead of ===
- **Never** leave console.log in production code
- **Never** mix callbacks, promises, and async/await inconsistently

## Checklist

Before merging JavaScript/TypeScript code, verify:

- [ ] TypeScript strict mode enabled
- [ ] No any types without explicit justification
- [ ] All async operations properly awaited or chained
- [ ] Error handling covers rejected promises
- [ ] ESLint passes with no errors
- [ ] Prettier formatting applied
- [ ] npm/pnpm/yarn test passes all tests
- [ ] Dependencies vulnerability-free (npm audit)
- [ ] No unused variables or imports
- [ ] Code reviewed for potential race conditions
