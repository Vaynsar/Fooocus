# Contributing to VAYNSAR

Thank you for your interest in contributing to VAYNSAR! This document provides guidelines for contributing to the project.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for everyone.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/yourusername/vaynsar/issues)
2. If not, create a new issue with:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - System information (OS, Python version, etc.)
   - Relevant logs or screenshots

### Suggesting Features

1. Check existing issues and discussions
2. Create a new issue with:
   - Clear feature description
   - Use case and benefits
   - Possible implementation approach

### Submitting Code

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass: `pytest`
6. Update documentation as needed
7. Commit with clear messages: `git commit -m 'Add amazing feature'`
8. Push to your fork: `git push origin feature/amazing-feature`
9. Open a Pull Request

## Development Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/vaynsar.git
cd vaynsar

# Add upstream remote
git remote add upstream https://github.com/original/vaynsar.git

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install
```

## Code Style

### Python
- Follow PEP 8
- Use type hints
- Maximum line length: 100 characters
- Use docstrings for functions and classes

```python
def example_function(param: str, value: int) -> bool:
    """
    Brief description of function.
    
    Args:
        param: Description of param
        value: Description of value
        
    Returns:
        Description of return value
    """
    pass
```

### JavaScript/React
- Use ES6+ features
- Functional components with hooks
- PropTypes or TypeScript for type checking
- 2-space indentation

```javascript
const ExampleComponent = ({ title, onAction }) => {
  const [state, setState] = useState(null);
  
  return (
    <div>{title}</div>
  );
};
```

## Testing

- Write tests for new features
- Maintain or improve code coverage
- Run full test suite before submitting PR

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## Documentation

- Update README.md for user-facing changes
- Update inline comments and docstrings
- Add examples for new features
- Update API documentation if needed

## Commit Messages

Use clear, descriptive commit messages:

- `feat: Add voice command for system reboot`
- `fix: Resolve camera feed connection issue`
- `docs: Update installation instructions`
- `test: Add tests for automation module`
- `refactor: Improve NLP engine performance`

## Pull Request Process

1. Update documentation
2. Add tests
3. Ensure all tests pass
4. Update CHANGELOG.md
5. Request review from maintainers

## Areas for Contribution

### High Priority
- [ ] Improve speech recognition accuracy
- [ ] Add more smart home device integrations
- [ ] Enhance security camera analytics
- [ ] Optimize LLM response time

### Features
- [ ] Mobile app (iOS/Android)
- [ ] Voice training for personalization
- [ ] Multi-user support
- [ ] Advanced automation rules
- [ ] Plugin system

### Documentation
- [ ] Video tutorials
- [ ] More examples
- [ ] Troubleshooting guide
- [ ] API reference

### Testing
- [ ] Increase test coverage
- [ ] Integration tests
- [ ] Performance tests
- [ ] UI/UX tests

## Questions?

Feel free to:
- Open an issue for discussion
- Join our Discord server
- Email: dev@vaynsar.example.com

Thank you for contributing to VAYNSAR! 🚀
