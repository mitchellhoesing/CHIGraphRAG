## 1. Think Before Coding

Don't assume. Don't hide confusion. Surface tradeoffs.

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them — don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

Minimum code that solves the problem. Nothing speculative.
- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.
- Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

Touch only what you must. Clean up only your own mess.

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it — don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

Define success criteria. Loop until verified.

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

# SYSTEM ARCHITECTURE & STANDARDS

Use a virtual environment for the packages in this project.

## 0. Variable naming convention

Use snake-casing. Do not write single character variable names. Variable names should be expressive to what they are.

## 1. Modular Design (OOP & SOLID)

Follow strict Object-Oriented and SOLID principles. Code must be decoupled, maintainable, and type-safe.

- **Single Responsibility (SRP):** Each class and function must have one, and only one, reason to change. Decompose monolithic logic into specialized modules.
- **Open/Closed (OCP):** Software entities should be open for extension but closed for modification. Favor composition over inheritance.
- **Liskov Substitution (LSP):** Subtypes must be entirely substitutable for their base types without breaking functionality.
- **Interface Segregation (ISP):** Prefer many small, specific interfaces over a single general-purpose interface.
- **Dependency Inversion (DIP):** High-level logic must depend on abstractions, not concrete implementations. Use Dependency Injection to provide external services.

### Implementation Constraints

- **Type Safety:** All function signatures must use explicit Python type hints.
- **Immutability:** Use `@dataclass(frozen=True)` for data structures to prevent side effects.
- **State Management:** Avoid global variables. Encapsulate state within appropriate class scopes.

## 2. Testing Protocol (TDD with pytest)

Adopt a "Test-First" workflow. Functional code is incomplete without verified test coverage.

Framework: Use pytest. Leverage functional tests and fixtures rather than class-based inheritance where possible.

Workflow:
- **Red:** Write a failing test in the `tests/` directory.
- **Green:** Implement the minimum code required to satisfy the test.
- **Refactor:** Clean up the implementation while maintaining passing tests.

Isolation: Mock all external I/O, network requests, and API calls.
- Use pytest-mock (the `mocker` fixture) for a cleaner API over standard `unittest.mock`.
- Tests must be deterministic and run offline.

Organization:
- Mirror the source directory structure within `tests/`.
- Naming: Use the `test_*.py` file prefix and `test_*` function prefix.
- Use `conftest.py` for shared fixtures across directory levels.

Execution: Run tests using the `pytest` command. For detailed output and coverage, use:

```
pytest --cov=src --cov-report=term-missing
```

## 3. Security & Integrity

Security is a primary constraint, not an afterthought.

- **Secrets:** Never hardcode credentials. Use environment variables and `.env` files. Ensure `.env` is in `.gitignore`.
- **Input Sanitization:** Treat all external data (user input, API responses, file reads) as untrusted. Validate types and bounds before processing.
- **Safe Serialization:** Avoid `pickle`. Use `json` or `yaml.safe_load` for data persistence.
- **Least Privilege:** Ensure components only have access to the data and permissions required for their specific task.
- **Error Handling:** Use explicit exception handling. Log detailed errors internally, but provide generic, safe messages to end-users to avoid info-leaks.
