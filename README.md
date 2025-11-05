# MIDI Genre Generator

A powerful Python tool for creating MIDI files in various musical styles and genres. Generate professional-sounding MIDI compositions with customizable instruments, chord progressions, and rhythmic patterns.

## ✨ Features

- 🎵 **Multiple Genre Support** - Reggae, Funk, Psychedelic Rock, House, and more
- 🎹 **Instrument Customization** - Bass, Guitar, Keys, Drums, Horns, Pads, and more
- 🎼 **Musical Theory Integration** - Support for all modes (Ionian, Dorian, Phrygian, etc.)
- 🎛️ **Live MIDI Mode** - Real-time MIDI output to hardware/software synthesizers
- 🎨 **Humanization** - Automatic velocity and timing variations for natural feel
- 📊 **Configurable Patterns** - Euclidean rhythms and style-specific patterns
- 🧪 **Comprehensive Testing** - Full test coverage with pytest

## 📋 Requirements

- **Python 3.10+** (tested with Python 3.10, 3.11, 3.12)
- **pip** package manager
- **Virtual environment** (recommended)
- **MIDI output device** (for live mode, optional)

## 🚀 Quick Start

### Installation

#### Option 1: Using the setup scripts (Recommended)

**Windows:**
```cmd
setup_environment.bat
```

**Linux/MacOS:**
```bash
bash setup_environment.sh
```

#### Option 2: Manual installation

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On Linux/MacOS:
source .venv/bin/activate

# Install dependencies
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"
```

### Running the Application

1. **Activate the virtual environment** (if not already active):
   ```bash
   # Windows
   .venv\Scripts\activate

   # Linux/MacOS
   source .venv/bin/activate
   ```

2. **Run the CLI application**:
   ```bash
   python src/cli_builder.py
   ```

3. **Follow the interactive prompts** to:
   - Choose a musical style (e.g., Reggae, House)
   - Select a substyle (e.g., Roots Reggae, Deep House)
   - Set BPM (tempo)
   - Select instruments
   - Choose key and mode
   - Choose octave range
   - Generate static MIDI file or live MIDI output

## 🎹 Usage Examples

### Generate a Static MIDI File

```bash
python src/cli_builder.py
```

Follow the prompts:
- Style: `Reggae`
- Substyle: `Roots Reggae`
- BPM: `75`
- Instruments: `Drums`, `Bass`, `Guitar`
- Key: `C`
- Mode: `ionian`
- Octave: `4`
- Live mode: `N`

Your MIDI file will be saved in the `output/` directory.

### Use Live MIDI Mode

For real-time MIDI output to a synthesizer or DAW:

```bash
python src/cli_builder.py
```

When prompted for live mode, answer `y` and select your MIDI output device.

## 🧪 Running Tests

The project includes comprehensive test coverage using pytest.

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_midi_generator.py -v

# Run tests in parallel (faster)
pytest -n auto
```

View the HTML coverage report by opening `htmlcov/index.html` in your browser.

## 📁 Project Structure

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
│   ├── test_cli_builder.py
│   ├── test_midi_generator.py
│   └── test_live_randomizer.py
├── output/                       # Generated MIDI files
├── pyproject.toml               # Modern Python project config
├── setup.py                     # Setup script
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🎼 Musical Concepts

### Modes

The generator supports all seven musical modes:
- **Ionian** (Major scale)
- **Dorian** (Minor with raised 6th)
- **Phrygian** (Minor with lowered 2nd)
- **Lydian** (Major with raised 4th)
- **Mixolydian** (Major with lowered 7th)
- **Aeolian** (Natural minor)
- **Locrian** (Diminished)

### Chord Progressions

Chord progressions are defined using Roman numeral notation:
- Uppercase (I, IV, V) = Major chords
- Lowercase (ii, iii, vi) = Minor chords

### Rhythmic Patterns

The generator uses **Euclidean rhythms** for natural-sounding patterns that distribute beats evenly across measures.

## 🔧 Configuration

### Adding New Styles

Edit `config/style_workflow_config.json` to add new styles:

```json
{
  "id": "new_style",
  "name": "New Style",
  "substyles": [
    {
      "id": "substyle_1",
      "name": "Substyle 1",
      "bpm_range": [100, 140],
      "chord_progression": ["I", "IV", "V", "I"],
      "length_bars": 8,
      "instrument_setup": [...]
    }
  ]
}
```

### Customizing Instruments

Instrument definitions in `config/style_workflow_config.json` include:
- MIDI channel assignments
- Frequency ranges
- Typical roles
- Articulation types
- Humanization profiles

## 🐛 Troubleshooting

### Common Issues

**No MIDI output devices found:**
- Install a virtual MIDI port like [loopMIDI](https://www.tobias-erichsen.de/software/loopmidi.html) (Windows) or use IAC Driver (macOS)

**Import errors:**
```bash
# Reinstall dependencies
pip install -e ".[dev]"
```

**Tests failing:**
```bash
# Clear cache and reinstall
pip cache purge
pip install -e ".[dev]" --force-reinstall
```

### Logs

Check `midi_generator.log` in the project root for detailed error messages and execution logs.

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Development Setup

```bash
# Install with development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Type checking
mypy src/
```

## 📄 License

This project is licensed under the MIT License. See the `LICENSE` file for details.

## 🙏 Acknowledgments

- Uses [pretty_midi](https://github.com/craffel/pretty-midi) for MIDI file creation
- Uses [mido](https://github.com/mido/mido) for real-time MIDI I/O
- Euclidean rhythm algorithm based on Godfried Toussaint's research

## 📚 Additional Resources

- [MIDI Specification](https://www.midi.org/specifications)
- [Music Theory Reference](https://www.musictheory.net/)
- [Euclidean Rhythms](https://cgm.cs.mcgill.ca/~godfried/publications/banff.pdf)

---

**Version:** 0.1.0
**Python:** 3.10+
**Last Updated:** 2025
