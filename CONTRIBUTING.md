# Contributing to bro-where-test

Thank you for your interest in improving the bro-where-test PR quality gate system! This guide will help you contribute effectively.

## Philosophy

Remember our core principles:
- **"No Plan, No Merge"** - Every change needs clear planning and context
- **"Bench or it didn't happen"** - Claims need evidence
- **Small PRs encouraged** - Focus on single, well-defined improvements

## How to Contribute

### 1. Types of Contributions

We welcome:
- **Bug fixes** in validation scripts or workflows
- **New language support** (e.g., Rust, Go, Java manual chapters)
- **Enhanced detection** for file types and patterns
- **Documentation improvements** and examples
- **AI integration** examples and tools
- **Template improvements** for better usability

### 2. Before You Start

1. **Check existing issues** to avoid duplicate work
2. **Open an issue** to discuss significant changes
3. **Review the manual** relevant to your contribution type
4. **Test locally** before submitting

### 3. Making Changes

#### For Script Changes

```bash
# Test Python changes
python3 -m py_compile scripts/pr_check_body.py
python3 scripts/pr_check_body.py examples/good_pr_example.md

# Test shell script changes
bash -n scripts/get_pr_diff.sh
bash scripts/get_pr_diff.sh origin/main HEAD
```

#### For Workflow Changes

```bash
# Validate YAML syntax
yamllint .github/workflows/*.yml

# Test locally using act (if available)
act pull_request --secret-file .env
```

#### For Manual Chapter Changes

Ensure each chapter follows the structure:
- **Must** section - Required practices
- **Never** section - Anti-patterns to avoid
- **Checklist** section - Verification items (use markdown checkboxes)

```bash
# Verify structure
grep -q "## Must" docs/manual/chapters/your-chapter.md
grep -q "## Never" docs/manual/chapters/your-chapter.md
grep -q "## Checklist" docs/manual/chapters/your-chapter.md
```

### 4. Submitting Your PR

Follow our own PR template! Your PR should include:

#### Plan (100+ characters)
Describe what you're changing and why. Be specific about the approach.

#### Context (100+ characters)
Explain the background. What problem does this solve? Link to related issues.

#### Checklist (3+ items)
- [ ] Changes made and tested
- [ ] Documentation updated
- [ ] Examples added or updated (if applicable)
- [ ] Scripts validated (syntax, functionality)
- [ ] Manual structure verified (if applicable)

#### Manuals Referenced (2+ chapters)
Reference at least 2 relevant manual chapters:
- [Testing](docs/manual/chapters/testing.md) - For all code changes
- [Architecture](docs/manual/chapters/architecture.md) - For structural changes
- Language-specific chapters - For language support additions
- [Security](docs/manual/chapters/security.md) - For validation logic changes

#### Verification
Include proof of your changes working:
- Test output showing success
- Example output demonstrating new functionality
- Screenshots for documentation changes

### 5. Code Style

#### Python
- Follow PEP 8
- Use type hints
- Include docstrings for public functions
- Keep functions focused and testable

#### Bash
- Use `set -euo pipefail`
- Quote variables
- Include descriptive comments
- Make scripts portable (avoid bashisms where possible)

#### YAML
- Use 2-space indentation
- Keep line length reasonable
- Add comments for complex logic

#### Markdown
- Use headers hierarchically
- Include code blocks with language tags
- Keep paragraphs concise
- Use lists for clarity

### 6. Testing Requirements

All contributions should include appropriate testing:

- **Script changes**: Test with valid and invalid inputs
- **Workflow changes**: Validate YAML syntax, test with sample PRs
- **Manual additions**: Ensure proper structure, test links
- **Examples**: Verify they demonstrate the concept clearly

### 7. Review Process

PRs will be reviewed for:
1. **Correctness** - Does it work as intended?
2. **Completeness** - Are all parts updated (code, docs, tests)?
3. **Clarity** - Is the change well-documented?
4. **Compatibility** - Does it break existing functionality?
5. **Quality** - Does it meet our own quality gates?

### 8. Getting Help

- **Questions?** Open a discussion issue
- **Stuck?** Ask in your PR, we're happy to help
- **Ideas?** Open a feature request issue

## Examples of Good Contributions

### Adding a New Language

1. Create manual chapter at `docs/manual/chapters/lang-{language}.md`
2. Update `docs/manual/index.md` to link to it
3. Add detection pattern in `scripts/get_pr_diff.sh`
4. Add verification keywords in `.github/workflows/pr-gates.yml`
5. Add suggestions in `.github/workflows/pr-suggest-manuals.yml`
6. Update README.md with new language support
7. Add example usage in examples/

### Improving Validation

1. Update `scripts/pr_check_body.py` with new logic
2. Add test cases (both passing and failing)
3. Update documentation to explain new validation
4. Provide examples demonstrating the improvement

### Enhancing Documentation

1. Update relevant files (README, manual chapters, etc.)
2. Ensure internal links work
3. Add examples where helpful
4. Keep language clear and concise

## Release Process

Maintainers will:
1. Review and merge PRs
2. Update version tags as needed
3. Generate release notes highlighting changes
4. Update documentation for major changes

## Code of Conduct

- Be respectful and constructive
- Focus on the code, not the person
- Welcome newcomers and help them learn
- Assume good intentions

## License

By contributing, you agree your contributions will be licensed under the MIT License.

---

Thank you for helping improve bro-where-test! 🎉
