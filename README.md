# bro-where-test 🚦

> **"No Plan, No Merge"** • **"Bench or it didn't happen"**

A production-grade PR quality gate system that enforces structured, well-documented, and thoroughly tested pull requests.

## 🎯 Philosophy

### No Plan, No Merge

Every code change should have a clear plan and context. PRs without proper documentation lead to:
- **Confusion** during code review
- **Technical debt** from undocumented decisions
- **Bugs** from incomplete understanding
- **Maintenance nightmares** months later

This system requires every PR to include:
- **Plan**: What you're changing and why
- **Context**: Background and problem being solved
- **Checklist**: Concrete items verified
- **Manuals Referenced**: Best practices followed
- **Verification**: Proof that it works

### Bench or it didn't happen

Performance claims need evidence. If you say "this is faster," show the benchmarks. If you claim "no regression," prove it with numbers.

This system enforces:
- Verification keywords based on file types
- Benchmark requirements for performance-sensitive changes
- Test evidence in PR descriptions

### Small PRs are encouraged

Smaller PRs are:
- **Easier to review** - Reviewers can focus deeply
- **Faster to merge** - Less back-and-forth
- **Safer to deploy** - Reduced blast radius
- **Simpler to revert** - If something goes wrong

This system supports small, focused changes through:
- Clear templates that encourage single-purpose PRs
- Automated suggestions based on changed files
- Quick validation of completeness

## 🏗️ What This Repository Provides

### 1. Structured PR Template

Located at `.github/pull_request_template.md`, enforces:
- **Plan** section (min 100 characters)
- **Context** section (min 100 characters)
- **Checklist** (min 3 items)
- **Manuals Referenced** (min 2 chapters)
- **Verification** (with test results, build output, performance data)

### 2. Development Manual

Comprehensive manual at `docs/manual/` with chapters on:

**Core Practices:**
- [Architecture](docs/manual/chapters/architecture.md) - System design patterns
- [Error Handling](docs/manual/chapters/error-handling.md) - Robust error management
- [Testing](docs/manual/chapters/testing.md) - Comprehensive testing strategies
- [Security](docs/manual/chapters/security.md) - Security best practices

**Operations & Performance:**
- [Observability](docs/manual/chapters/observability.md) - Logging and monitoring
- [Performance Regression](docs/manual/chapters/perf-regression.md) - Performance testing

**Language-Specific:**
- [C++](docs/manual/chapters/lang-cpp.md) - Modern C++ practices
- [JavaScript/TypeScript](docs/manual/chapters/lang-js-ts.md) - JS/TS guidelines
- [Python](docs/manual/chapters/lang-python.md) - Python standards

**Build Systems:**
- [CMake](docs/manual/chapters/cmake-build.md) - CMake best practices

Each chapter follows a **Must/Never/Checklist** structure for clarity.

### 3. GitHub Actions Workflows

#### `pr-gates.yml` - Quality Gate Enforcement

Automatically validates:
- PR body structure and content minimums
- Checklist item count
- Manual chapter references
- File-type-specific verification keywords:
  - C++/MLIR: `ctest`, `lit`, `FileCheck`
  - CMake: `cmake -S ... -B ...`
  - JS/TS: `npm test`, `pnpm test`, `yarn test`
  - Python: `pytest`, `python -m unittest`
  - Performance-sensitive: `benchmark`, `perf`, `profile`

#### `pr-suggest-manuals.yml` - Intelligent Suggestions

Automatically:
- Detects changed file types
- Suggests relevant manual chapters
- Extracts top 3 checklist items from each chapter
- Comments recommendations on the PR

### 4. Validation Scripts

- **`scripts/pr_check_body.py`** - Python script for PR body validation
  - Configurable minimums
  - Clear error messages
  - Used by CI and locally

- **`scripts/get_pr_diff.sh`** - Shell script for file detection
  - Categorizes changed files by type
  - Exports data for GitHub Actions
  - Useful for local analysis

## 🚀 Quick Start

### For Contributors

1. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/my-improvement
   ```

2. **Make focused changes** - Keep PRs small and single-purpose

3. **Review relevant manual chapters**:
   - Read at least 2 manual chapters related to your changes
   - Use their checklists to verify your work

4. **Create a PR** - The template will guide you through required sections

5. **Verify locally** (optional):
   ```bash
   # Save your PR description to a file
   # Run validation
   python3 scripts/pr_check_body.py pr_description.txt
   ```

6. **Pass the quality gates** - CI will verify all requirements

### For Repository Owners

1. **Copy this repository structure** to your project:
   ```bash
   # Copy the key directories
   cp -r .github/ your-repo/.github/
   cp -r docs/manual/ your-repo/docs/manual/
   cp -r scripts/ your-repo/scripts/
   ```

2. **Customize minimum requirements** in `.github/workflows/pr-gates.yml`:
   ```yaml
   --min-plan-length 100      # Adjust as needed
   --min-context-length 100   # Adjust as needed
   --min-checklist-items 3    # Adjust as needed
   --min-manual-refs 2        # Adjust as needed
   ```

3. **Adapt manual chapters** to your project's conventions

4. **Update file detection patterns** in `scripts/get_pr_diff.sh` if you have other file types

## 📋 Example PR

Here's what a good PR looks like:

```markdown
## Plan
Refactor the authentication service to use JWT tokens instead of session cookies.
This improves scalability by making the auth layer stateless and enables easier
horizontal scaling of the application servers.

## Context
Current session-based auth stores state in Redis, creating a single point of
bottleneck. With JWT, each request is self-contained, reducing latency and
improving reliability. This is part of our Q1 scalability initiative.

## Checklist
- [x] Implement JWT token generation and validation
- [x] Update authentication middleware
- [x] Add token refresh endpoint
- [x] Update tests for new auth flow
- [x] Document token format and claims

## Manuals Referenced
- [Security](docs/manual/chapters/security.md) - JWT security best practices
- [Testing](docs/manual/chapters/testing.md) - Test coverage guidelines

## Verification

### Test Results
```
npm test
PASS tests/auth.test.ts
  ✓ generates valid JWT tokens (12ms)
  ✓ validates token signatures (8ms)
  ✓ rejects expired tokens (15ms)
  ...
Tests: 24 passed, 24 total
```

### Performance Impact
```
Before: 45ms avg auth latency
After:  12ms avg auth latency
Improvement: 73% reduction
```
```

## 🎓 Advanced Usage

### Local Pre-commit Hook

Add this to `.git/hooks/pre-commit`:

```bash
#!/bin/bash
# Validate PR template compliance before commit
python3 scripts/pr_check_body.py .git/COMMIT_EDITMSG 2>/dev/null || true
```

### CI/CD Integration

The quality gates are designed to integrate seamlessly with:
- Branch protection rules
- Required status checks
- Auto-merge workflows
- Code review assignment

### Custom File Type Detection

Edit `scripts/get_pr_diff.sh` to add your file types:

```bash
RUST_FILES=$(echo "$CHANGED_FILES" | grep -E '\.rs$' || true)
GO_FILES=$(echo "$CHANGED_FILES" | grep -E '\.go$' || true)
```

Then update `.github/workflows/pr-gates.yml` to add verification requirements.

## 🔮 Future Extensions

### AI Agent Layer (Coming Soon)

This system is designed to support AI-powered enhancements:

- **Automated PR description generation** from commits
- **Intelligent manual chapter suggestions** based on code analysis
- **Automated test generation** for new code
- **Performance regression prediction** from code changes
- **Security vulnerability scanning** integrated with manual references

The structured format makes it easy to integrate AI tools that can:
1. Parse PR descriptions programmatically
2. Validate against manual best practices
3. Generate suggestions automatically
4. Learn from historical PR quality metrics

## 🛠️ Maintenance

### Updating Manual Chapters

Manual chapters should evolve with your team's practices:

1. Review manual chapters quarterly
2. Add new patterns discovered during code review
3. Remove outdated practices
4. Keep checklists actionable and specific

### Adjusting Quality Gates

Quality gates should match your team's maturity:

- **Start lenient** - Lower minimums for new teams
- **Gradually increase** - Raise standards as habits form
- **Monitor metrics** - Track PR quality trends
- **Iterate** - Adjust based on feedback

## 🤝 Contributing

This repository is a template for other projects. Improvements welcome:

1. Enhanced validation logic
2. Additional language support
3. Better error messages
4. Integration examples
5. AI agent implementations

## 📜 License

MIT License - See [LICENSE](LICENSE) for details.

## 🎉 Why This Matters

Good documentation isn't bureaucracy—it's **respect** for your teammates and your future self.

- **Respect reviewers' time** with clear context
- **Respect future maintainers** with thorough documentation
- **Respect users** with well-tested changes
- **Respect yourself** by making debugging easier months later

**No Plan, No Merge** isn't about paperwork. It's about **craftsmanship**.

---

Made with 💙 by developers who care about code quality
