# Contributing to GitHub Repository Explainer

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone <your-fork-url>`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test your changes
6. Commit: `git commit -m "Add your feature"`
7. Push: `git push origin feature/your-feature-name`
8. Create a Pull Request

## Development Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
streamlit run src/app.py

# Or use Docker
make up
```

## Code Style

- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and small

## Testing

Before submitting a PR:

1. Test with multiple repository types
2. Verify both CLI and web UI work
3. Check Docker deployment
4. Ensure no breaking changes

## Areas for Contribution

- **New Features**: Branch analysis, comparison tools, visualization
- **Improvements**: Better error handling, performance optimization
- **Documentation**: Tutorials, examples, translations
- **Bug Fixes**: Report and fix issues

## Questions?

Open an issue for discussion before starting major changes.
