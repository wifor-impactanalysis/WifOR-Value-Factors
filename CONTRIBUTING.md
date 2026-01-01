# Contributing to WifOR Value Factors

**Author**: Dimitrij Euler (assisted by Claude)
**Based on**: WifOR Institute
**Last Updated**: 2026-01-01

Thank you for your interest in contributing to the WifOR Value Factors project! This document provides guidelines for contributing to this repository.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Process](#contributing-process)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Documentation](#documentation)
- [Issue Guidelines](#issue-guidelines)
- [Pull Request Guidelines](#pull-request-guidelines)

## Code of Conduct

This project follows a standard code of conduct. Please be respectful and professional in all interactions.

## Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/your-username/WifOR-Value-Factors.git
   cd WifOR-Value-Factors
   ```
3. Set up the development environment (see [Development Setup](#development-setup))

## Development Setup

### Prerequisites

- Python 3.8 or higher
- Git

### Environment Setup

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -e .[dev]  # Install development dependencies
   ```

3. Configure your local environment:
   - Copy `config.yaml` and adjust paths for your local data structure
   - Ensure you have access to the required data files

## Contributing Process

1. **Create an Issue**: For new features or bug reports, please create an issue first to discuss the changes.

2. **Create a Branch**: Create a feature branch from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Changes**: Implement your changes following the coding standards.

4. **Test**: Ensure your changes don't break existing functionality.

5. **Commit**: Make clear, descriptive commits:
   ```bash
   git commit -m "Add: Brief description of what you added"
   ```

6. **Push**: Push your branch to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Pull Request**: Create a pull request against the `main` branch.

## Coding Standards

### Python Style

- Follow [PEP 8](https://pep8.org/) style guidelines
- Use [Black](https://black.readthedocs.io/) for code formatting:
  ```bash
  black *.py
  ```
- Use [flake8](https://flake8.pycqa.org/) for linting:
  ```bash
  flake8 *.py
  ```

### Code Organization

- Keep functions focused and single-purpose
- Use descriptive variable and function names
- Add docstrings to all functions and classes
- Follow existing patterns in the codebase

### Configuration

- Use the `config.yaml` file for configuration
- Avoid hardcoded paths and values in scripts
- Make scripts configurable and reusable

### Error Handling

- Add appropriate error handling for file operations
- Validate input data before processing
- Provide meaningful error messages

## Testing

While comprehensive tests may be challenging due to data dependencies:

- Test your changes with sample data if possible
- Verify that scripts run without errors
- Check that output files are generated correctly
- Validate coefficient calculations manually for key scenarios

## Documentation

### Code Documentation

- Add docstrings to all functions and classes:
  ```python
  def calculate_coefficient(data, deflator):
      """
      Calculate environmental coefficient with inflation adjustment.
      
      Args:
          data (pd.DataFrame): Raw coefficient data
          deflator (pd.DataFrame): GDP deflator data
          
      Returns:
          pd.DataFrame: Adjusted coefficients
      """
  ```

### README Updates

- Update README.md if you add new scripts or change functionality
- Keep documentation in sync with code changes

### Configuration Documentation

- Document new configuration options in `config.yaml`
- Update examples if you change configuration structure

## Issue Guidelines

When creating issues:

### Bug Reports

Include:
- Clear description of the bug
- Steps to reproduce
- Expected vs. actual behavior
- Python version and environment details
- Relevant error messages or logs

### Feature Requests

Include:
- Clear description of the proposed feature
- Use case and motivation
- Possible implementation approach
- Any breaking changes

## Pull Request Guidelines

### Before Submitting

- [ ] Code follows style guidelines
- [ ] Changes are tested locally
- [ ] Documentation is updated
- [ ] Commit messages are clear and descriptive

### PR Description

Include:
- Summary of changes
- Related issue number(s)
- Type of change (bug fix, new feature, etc.)
- Testing performed
- Any breaking changes

### Review Process

- All pull requests require review
- Address reviewer feedback promptly
- Keep pull requests focused and atomic
- Rebase and squash commits when appropriate

## Types of Contributions

### High Priority
- Bug fixes in coefficient calculations
- Performance improvements
- Better error handling and validation
- Documentation improvements

### Medium Priority
- New coefficient types or indicators
- Configuration enhancements
- Code refactoring for maintainability
- Unit tests and test data

### Low Priority
- UI/UX improvements (if applicable)
- Additional output formats
- Advanced features

## Questions?

If you have questions about contributing:
- Check existing issues and documentation
- Create a new issue with the `question` label
- Contact the development team

Thank you for contributing to the WifOR Value Factors project!