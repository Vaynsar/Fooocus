# Contributing to VAYNSAR

Thank you for your interest in contributing to VAYNSAR! This document provides guidelines and information for contributors.

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker and Docker Compose
- Git

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/your-username/vaynsar.git
   cd vaynsar
   ```

2. **Environment Setup**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Backend Development**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

4. **Frontend Development**
   ```bash
   cd frontend
   npm install
   ```

5. **Start Development Environment**
   ```bash
   docker-compose -f docker-compose.dev.yml up -d
   ```

## 🎯 How to Contribute

### Types of Contributions

- **Bug Reports**: Help us identify and fix issues
- **Feature Requests**: Suggest new functionality
- **Code Contributions**: Implement features or fix bugs
- **Documentation**: Improve guides, API docs, or code comments
- **Testing**: Add test coverage or improve existing tests
- **UI/UX**: Enhance the holographic interface and user experience

### Reporting Issues

Before creating an issue, please:

1. Check existing issues to avoid duplicates
2. Use the appropriate issue template
3. Provide detailed reproduction steps
4. Include system information and logs

**Bug Report Template:**
```markdown
**Description**
Brief description of the issue

**Steps to Reproduce**
1. Step one
2. Step two
3. Step three

**Expected Behavior**
What should happen

**Actual Behavior**
What actually happens

**Environment**
- OS: [e.g., Ubuntu 22.04]
- Python version: [e.g., 3.11.5]
- Node.js version: [e.g., 18.17.0]
- Docker version: [e.g., 24.0.5]

**Logs**
```
Include relevant log output
```
```

### Feature Requests

Use the feature request template:

```markdown
**Feature Description**
Clear description of the proposed feature

**Use Case**
Why is this feature needed?

**Proposed Implementation**
How should this be implemented?

**Additional Context**
Any other relevant information
```

## 💻 Development Guidelines

### Code Style

#### Python (Backend)
- Follow PEP 8 style guide
- Use Black for code formatting: `black .`
- Use flake8 for linting: `flake8 .`
- Use type hints where appropriate
- Maximum line length: 88 characters

#### TypeScript/JavaScript (Frontend)
- Use Prettier for formatting
- Follow ESLint rules
- Use TypeScript for type safety
- Use meaningful component and variable names

#### General Guidelines
- Write self-documenting code
- Add comments for complex logic
- Use descriptive commit messages
- Keep functions small and focused

### Project Structure

```
vaynsar/
├── backend/
│   ├── core/           # Core AI components
│   ├── modules/        # Feature modules
│   ├── api/           # API routes
│   ├── integrations/  # External integrations
│   ├── tests/         # Backend tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── hooks/      # Custom hooks
│   │   ├── styles/     # Styling
│   │   └── utils/      # Utilities
│   ├── tests/          # Frontend tests
│   └── package.json
└── docs/              # Documentation
```

### Adding New Features

#### Backend Modules

1. Create module in `backend/modules/`
2. Implement required interface:
   ```python
   class NewModule:
       def __init__(self, db_manager):
           self.db_manager = db_manager
           self.is_initialized = False
       
       async def initialize(self):
           """Initialize the module"""
           pass
       
       async def handle_command(self, intent, entities, parameters):
           """Handle commands for this module"""
           pass
       
       async def get_status(self):
           """Get module status"""
           pass
       
       async def cleanup(self):
           """Cleanup resources"""
           pass
   ```

3. Register in `ActionExecutor`
4. Add API endpoints
5. Write tests

#### Frontend Components

1. Create component in `src/components/`
2. Use TypeScript interfaces
3. Follow styled-components patterns
4. Add to main navigation if needed
5. Write tests

### Testing

#### Backend Tests
```bash
cd backend
python -m pytest tests/ -v --cov=. --cov-report=html
```

#### Frontend Tests
```bash
cd frontend
npm test
npm run test:coverage
```

#### Integration Tests
```bash
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

### Documentation

- Update README.md for new features
- Add docstrings to Python functions
- Comment complex TypeScript/React code
- Update API documentation
- Add examples for new functionality

## 🔄 Pull Request Process

### Before Submitting

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Follow coding standards
   - Add tests for new functionality
   - Update documentation

3. **Test Your Changes**
   ```bash
   # Run all tests
   ./scripts/run-tests.sh
   
   # Check code quality
   ./scripts/check-quality.sh
   ```

4. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat: add new feature description"
   ```

### Commit Message Format

Use conventional commits:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes
- `refactor:` Code refactoring
- `test:` Adding or updating tests
- `chore:` Maintenance tasks

Examples:
```
feat: add voice emotion detection to TTS engine
fix: resolve WebSocket connection timeout issue
docs: update API documentation for health module
test: add unit tests for security module
```

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
```

### Review Process

1. **Automated Checks**
   - All tests must pass
   - Code quality checks must pass
   - No merge conflicts

2. **Code Review**
   - At least one maintainer review required
   - Address all review comments
   - Ensure backward compatibility

3. **Merge**
   - Squash and merge for feature branches
   - Update changelog if needed

## 🏗️ Architecture Guidelines

### Backend Architecture

- **Modular Design**: Each feature is a separate module
- **Dependency Injection**: Use dependency injection for testability
- **Async/Await**: Use async programming for I/O operations
- **Error Handling**: Comprehensive error handling and logging
- **Type Safety**: Use type hints throughout

### Frontend Architecture

- **Component-Based**: Reusable React components
- **State Management**: Use React hooks and context
- **Real-time Updates**: WebSocket integration
- **3D Graphics**: Three.js for holographic interface
- **Responsive Design**: Works on different screen sizes

### Database Design

- **Normalized Schema**: Proper database normalization
- **Migrations**: Use Alembic for database migrations
- **Indexing**: Proper indexing for performance
- **Relationships**: Clear foreign key relationships

## 🧪 Testing Guidelines

### Test Coverage

- Aim for >80% code coverage
- Test both happy path and error cases
- Include integration tests
- Test API endpoints
- Test WebSocket functionality

### Test Types

1. **Unit Tests**: Test individual functions/methods
2. **Integration Tests**: Test module interactions
3. **API Tests**: Test REST endpoints
4. **E2E Tests**: Test complete user workflows
5. **Performance Tests**: Test system performance

### Mock Data

- Use consistent mock data across tests
- Create realistic test scenarios
- Test edge cases and error conditions

## 📝 Documentation Standards

### Code Documentation

- **Python**: Use Google-style docstrings
- **TypeScript**: Use JSDoc comments
- **API**: OpenAPI/Swagger documentation
- **Architecture**: Maintain architecture diagrams

### User Documentation

- **Setup Guides**: Clear installation instructions
- **User Guides**: How to use features
- **API Reference**: Complete API documentation
- **Troubleshooting**: Common issues and solutions

## 🚀 Release Process

### Version Numbering

Follow Semantic Versioning (SemVer):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

1. Update version numbers
2. Update changelog
3. Run full test suite
4. Build and test Docker images
5. Create release notes
6. Tag release in Git
7. Deploy to staging
8. Deploy to production

## 🤝 Community Guidelines

### Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Provide constructive feedback
- Focus on the issue, not the person
- Help others learn and grow

### Communication

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and ideas
- **Pull Requests**: Code review and discussion
- **Discord**: Real-time chat (if available)

### Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Annual contributor highlights

## 📚 Resources

### Learning Resources

- **FastAPI**: https://fastapi.tiangolo.com/
- **React**: https://reactjs.org/docs/
- **Three.js**: https://threejs.org/docs/
- **Ollama**: https://ollama.ai/
- **Home Assistant**: https://www.home-assistant.io/docs/

### Development Tools

- **VS Code Extensions**: Python, TypeScript, Docker
- **Database Tools**: pgAdmin, Redis Commander
- **API Testing**: Postman, Insomnia
- **Git GUI**: GitKraken, SourceTree

## ❓ Getting Help

If you need help:

1. Check existing documentation
2. Search GitHub issues
3. Ask in GitHub Discussions
4. Contact maintainers

## 🙏 Thank You

Thank you for contributing to VAYNSAR! Your efforts help make this project better for everyone.

---

*"The best way to predict the future is to build it."* - VAYNSAR Team