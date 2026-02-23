# Python Best Practices

Guidelines for writing clean, maintainable Python code.

## Must

- **Must** follow PEP 8 style guide
- **Must** use type hints for function signatures
- **Must** use virtual environments for dependency isolation
- **Must** document public APIs with docstrings
- **Must** handle exceptions explicitly
- **Must** use context managers for resource management
- **Must** leverage standard library where possible
- **Must** use f-strings for string formatting

## Never

- **Never** use mutable default arguments
- **Never** catch exceptions without handling them
- **Never** import * from modules
- **Never** use bare except clauses
- **Never** mix tabs and spaces
- **Never** ignore linter warnings without justification
- **Never** mutate iterables while iterating over them

## Checklist

Before merging Python code, verify:

- [ ] PEP 8 compliance checked (ruff, black, or pylint)
- [ ] Type hints added to all public functions
- [ ] Docstrings present for public APIs
- [ ] pytest or python -m unittest tests pass
- [ ] No bare except clauses without re-raising
- [ ] Context managers used for file I/O and resources
- [ ] Requirements.txt or pyproject.toml updated
- [ ] No mutable default arguments
- [ ] Virtual environment used for testing
- [ ] Code coverage meets project standards
