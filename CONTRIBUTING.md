# Contributing to MIDI Genre Generator

Thank you for your interest in contributing to the MIDI Genre Generator! This document provides guidelines and instructions for development.

## Development Environment Setup

### Prerequisites

- Python 3.10 or higher
- Git
- A virtual environment tool (venv, virtualenv, or conda)

### Setting Up Your Development Environment

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd midi-genre-generator
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**:
   ```bash
   # On Windows
   .venv\Scripts\activate

   # On Linux/MacOS
   source .venv/bin/activate
   ```

4. **Install dependencies**:
   ```bash
   # Install core dependencies
   pip install --upgrade pip
   pip install -r requirements.txt

   # Install development dependencies
   pip install pytest pytest-cov pytest-mock black isort flake8 mypy
   ```

5. **Verify installation**:
   ```bash
   python src/cli_builder.py --help
   ```

## Running Tests

### Run All Tests

```bash
pytest
```

### Run Tests with Coverage

```bash
pytest --cov=src --cov-report=html --cov-report=term
```

### Run Specific Test Files

```bash
pytest tests/test_midi_generator.py -v
pytest tests/test_live_randomizer.py -v
pytest tests/test_cli_builder.py -v
```

### View Coverage Report

After running tests with coverage, open `htmlcov/index.html` in your browser.

## Code Style and Quality

### Format Code with Black

```bash
black src/ tests/
```

### Sort Imports with isort

```bash
isort src/ tests/
```

### Run Linter

```bash
flake8 src/ tests/
```

### Type Checking

```bash
mypy src/
```

## Project Structure

```
midi-genre-generator/
├── src/                          # Source code
│   ├── __init__.py              # Package initialization
│   ├── cli_builder.py           # Main CLI application
│   ├── midi_generator.py        # MIDI file generation
│   └── live_randomizer.py       # Live grid generation
├── config/                       # Configuration files
│   └── style_workflow_config.json  # Genre/style definitions
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── test_cli_builder.py
│   ├── test_midi_generator.py
│   └── test_live_randomizer.py
├── output/                       # Generated MIDI files
├── pyproject.toml               # Modern Python project config
├── requirements.txt             # Python dependencies
└── README.md                    # Project documentation
```

## Making Changes

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### 2. Make Your Changes

- Write clean, readable code
- Follow PEP 8 style guidelines
- Add docstrings to functions and classes
- Update tests for new functionality

### 3. Write Tests

- All new features should have corresponding tests
- Aim for >80% code coverage
- Test edge cases and error handling

### 4. Run Tests and Linters

```bash
# Run tests
pytest

# Format code
black src/ tests/
isort src/ tests/

# Check code quality
flake8 src/ tests/
```

### 5. Commit Your Changes

```bash
git add .
git commit -m "feat: Add your feature description"
```

Follow conventional commit format:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `test:` Test additions/changes
- `refactor:` Code refactoring
- `style:` Code style changes
- `chore:` Build process or auxiliary tool changes

### 6. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a pull request on GitHub.

## Adding New Musical Styles

To add a new musical style:

1. Edit `config/style_workflow_config.json`
2. Add your style under the `styles` array:

```json
{
  "id": "new_style",
  "name": "New Style Name",
  "substyles": [
    {
      "id": "substyle_1",
      "name": "Substyle Name",
      "bpm_range": [100, 140],
      "chord_progression": ["I", "IV", "V", "I"],
      "length_bars": 8,
      "key_range": {"low": 3, "high": 5},
      "instrument_setup": [
        {
          "instrument_id": "Drums",
          "style_density_modifier": 1.0,
          "density_interpretation": "tiered_from_pattern",
          "patterns": {
            "kick": [true, false, false, false, true, false, false, false,
                    true, false, false, false, true, false, false, false],
            "snare": [false, false, false, false, true, false, false, false,
                     false, false, false, false, true, false, false, false]
          }
        }
      ]
    }
  ]
}
```

3. Test your new style:
```bash
python src/cli_builder.py
```

## Testing Guidelines

### Unit Tests

- Test individual functions in isolation
- Use mocks for external dependencies
- Cover edge cases and error conditions

### Integration Tests

- Test how components work together
- Verify end-to-end functionality
- Test with real configuration files

### Test Coverage Goals

- Minimum 80% overall coverage
- 100% coverage for critical functions
- All edge cases should be tested

## Documentation

### Code Documentation

- Use docstrings for all public functions and classes
- Follow Google-style docstring format
- Include parameter types and return types

Example:
```python
def generate_midi(filename: str, substyle_config: dict, ...) -> None:
    """
    Generate a MIDI file from the given configuration.

    Args:
        filename: Output file path for the MIDI file
        substyle_config: Dictionary containing substyle configuration
        ...

    Returns:
        None. The function writes the MIDI file to disk.

    Raises:
        ValueError: If substyle_config is invalid
        IOError: If file cannot be written
    """
```

### README Updates

- Update README.md when adding major features
- Include usage examples
- Update the feature list

## Troubleshooting

### Import Errors

If you encounter import errors:
```bash
export PYTHONPATH="${PYTHONPATH}:${PWD}/src"
```

### Test Failures

1. Check that all dependencies are installed
2. Verify Python version (3.10+)
3. Check the test logs for specific errors
4. Run individual tests to isolate issues

### MIDI Library Issues

If you have issues with pretty_midi or mido:
```bash
# Try installing without build isolation
pip install --no-build-isolation pretty-midi mido

# Or use conda (alternative)
conda install -c conda-forge pretty_midi mido
```

## Questions or Issues?

- Open an issue on GitHub
- Check existing issues for solutions
- Review the documentation in `README.md`

## License

By contributing to MIDI Genre Generator, you agree that your contributions will be licensed under the MIT License.
