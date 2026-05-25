# Contributing to AutoClip AI

First off, thank you for considering contributing to AutoClip AI! 🎉

This document provides guidelines for contributing to make the process smooth and effective.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on the project's goals

## How to Contribute

### 1. Reporting Bugs

Open an issue using the **Bug Report** template. Include:
- Clear description of the bug
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Python version, FFmpeg version)
- Error logs if available

### 2. Suggesting Features

Open an issue using the **Feature Request** template. Describe:
- The problem your feature solves
- How the feature would work
- Why it fits into the project's 5W1H architecture
- Any references or examples

### 3. Pull Requests

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes**, following our code style
4. **Add tests** for your changes
5. **Update documentation** if needed
6. **Run the test suite**: `pytest tests/`
7. **Commit** with clear messages: `git commit -m 'Add: amazing feature description'`
8. **Push**: `git push origin feature/amazing-feature`
9. **Open a Pull Request** against the `main` branch

### PR Guidelines

- **One PR = One Feature/Fix**: Keep changes focused
- **Write Tests**: All new code should have tests
- **Document**: Update relevant docs
- **Follow Style**: Run `black` and `isort` before committing
- **Pass CI**: All tests must pass

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/autoclip-ai.git
cd autoclip-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Install dev dependencies
pip install -r requirements.txt
pip install -e ".[dev]"

# Verify setup
pytest tests/ -v
```

## Code Style

We use **Black** for formatting and **Ruff** for linting:

```bash
# Format code
black src/ tests/

# Check formatting
black --check src/ tests/

# Lint
ruff check src/ tests/

# Sort imports
isort src/ tests/
```

## Project Architecture

Before contributing, understand our **5W1H architecture**:

| Component | Purpose |
|-----------|---------|
| `agents/` | 6 specialized AI agents for video production |
| `core/` | Pipeline engine and orchestrator |
| `plugins/` | Extensible plugin system |
| `api/` | REST API for external integration |
| `utils/` | Shared utilities |
| `tests/` | Comprehensive test suite |

### Agent Development

When adding or modifying agents:
1. Agents must have a clear `name` attribute
2. Each agent is independently replaceable
3. Agents communicate through the `PipelineContext`
4. Add agent-specific tests in `tests/test_agents.py`

### Plugin Development

Plugins extend functionality without modifying core code:
1. Extend `Plugin` base class
2. Define actions via `get_actions()`
3. Implement `execute_action()` for each action
4. Submit as separate PR

## Testing

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_agents.py -v

# Run with coverage
pytest --cov=autoclip tests/

# Run specific test
pytest tests/test_agents.py::TestDirectorAgent::test_director_style_presets -v

# Run without slow/integration tests
pytest -m "not slow and not integration"
```

### Writing Tests

- Use `pytest` fixtures for setup
- Mock external services (LLM APIs, network calls)
- Cover edge cases and error conditions
- Test both unit and integration levels

## Documentation

- **Code Documentation**: Python docstrings (Google style)
- **Architecture Docs**: In `docs/architecture/`
- **Plugin Docs**: In `docs/plugins/`
- **API Docs**: In `docs/api/`

## Release Process

1. Update `CHANGELOG.md`
2. Bump version in `pyproject.toml`
3. Update version in `config.py`
4. Run full test suite
5. Tag release: `git tag -a v1.x.x -m "Release v1.x.x"`
6. Push tag: `git push --tags`

## Questions?

- Open a [GitHub Discussion](https://github.com/yourusername/autoclip-ai/discussions)
- Join our community Discord (coming soon)
- Email: support@autoclip.ai

Thank you for contributing! 🚀