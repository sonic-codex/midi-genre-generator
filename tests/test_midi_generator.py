"""Comprehensive tests for midi_generator module."""

import os
import tempfile
import pytest
import pretty_midi
from unittest.mock import patch, MagicMock

# Add src to path for imports
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from midi_generator import (
    clamp_pitch,
    chord_to_pitches,
    apply_drum_pattern,
    generate_midi,
    GM_DRUM_MAP,
    INSTRUMENT_RANGES
)


class TestClampPitch:
    """Tests for the clamp_pitch function."""

    def test_clamp_pitch_within_range(self):
        """Test that a pitch within range is not clamped."""
        result = clamp_pitch(60, 40, 80)
        assert 40 <= result <= 80
        assert result % 12 == 60 % 12  # Same pitch class

    def test_clamp_pitch_too_low(self):
        """Test clamping a pitch that's too low."""
        result = clamp_pitch(30, 40, 80)
        assert 40 <= result <= 80
        assert result % 12 == 30 % 12  # Same pitch class
        assert result > 30

    def test_clamp_pitch_too_high(self):
        """Test clamping a pitch that's too high."""
        result = clamp_pitch(100, 40, 80)
        assert 40 <= result <= 80
        assert result % 12 == 100 % 12  # Same pitch class
        assert result < 100

    def test_clamp_pitch_edge_cases(self):
        """Test edge cases for pitch clamping."""
        # At lower boundary
        result = clamp_pitch(40, 40, 80)
        assert result == 40

        # At upper boundary
        result = clamp_pitch(80, 40, 80)
        assert result == 80


class TestChordToPitches:
    """Tests for the chord_to_pitches function."""

    def test_major_chord_ionian(self):
        """Test generating a major I chord in Ionian mode."""
        pitches = chord_to_pitches('I', 60, 'ionian')  # C major
        assert len(pitches) == 3
        assert pitches[0] == 60  # Root
        assert pitches[1] == 64  # Major third
        assert pitches[2] == 67  # Perfect fifth

    def test_major_chord_IV(self):
        """Test generating a major IV chord."""
        pitches = chord_to_pitches('IV', 60, 'ionian')  # F major in C
        assert len(pitches) == 3
        assert pitches[0] == 65  # F
        assert pitches[1] == 69  # A
        assert pitches[2] == 72  # C

    def test_minor_chord_ii(self):
        """Test generating a minor ii chord."""
        pitches = chord_to_pitches('ii', 60, 'ionian')  # D minor in C
        assert len(pitches) == 3
        assert pitches[0] == 62  # D
        assert pitches[1] == 65  # F (minor third)
        assert pitches[2] == 69  # A

    def test_dorian_mode(self):
        """Test chord generation in Dorian mode."""
        pitches = chord_to_pitches('I', 60, 'dorian')
        assert len(pitches) == 3
        # Dorian should produce different intervals

    def test_aeolian_mode(self):
        """Test chord generation in Aeolian (natural minor) mode."""
        pitches = chord_to_pitches('i', 60, 'aeolian')
        assert len(pitches) == 3
        assert pitches[1] - pitches[0] == 3  # Minor third

    def test_all_roman_numerals(self):
        """Test that all roman numerals produce valid chords."""
        numerals = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII',
                    'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii']
        for numeral in numerals:
            pitches = chord_to_pitches(numeral, 60, 'ionian')
            assert len(pitches) == 3
            assert all(isinstance(p, int) for p in pitches)


class TestApplyDrumPattern:
    """Tests for the apply_drum_pattern function."""

    def test_apply_drum_pattern_basic(self):
        """Test basic drum pattern application."""
        inst = pretty_midi.Instrument(program=0, is_drum=True)
        beats = [1, 5, 9, 13]  # Kick on quarter notes
        beat_dur = 0.5

        apply_drum_pattern(inst, beats, 'kick', beat_dur, velocity=100)

        assert len(inst.notes) == 4
        for note in inst.notes:
            assert note.pitch == GM_DRUM_MAP['kick']
            assert note.velocity == 100

    def test_apply_drum_pattern_invalid_role(self):
        """Test that invalid drum role doesn't add notes."""
        inst = pretty_midi.Instrument(program=0, is_drum=True)
        beats = [1, 2, 3]

        apply_drum_pattern(inst, beats, 'invalid_drum', 0.5)

        assert len(inst.notes) == 0

    def test_apply_drum_pattern_timing(self):
        """Test that drum pattern timing is correct."""
        inst = pretty_midi.Instrument(program=0, is_drum=True)
        beats = [1, 2]
        beat_dur = 1.0

        apply_drum_pattern(inst, beats, 'snare', beat_dur)

        assert len(inst.notes) == 2
        # Check timing calculations
        assert inst.notes[0].start < inst.notes[0].end
        assert inst.notes[1].start < inst.notes[1].end


class TestGenerateMIDI:
    """Tests for the generate_midi function."""

    @pytest.fixture
    def sample_config(self):
        """Create a sample configuration for testing."""
        return {
            'master_instrument_definitions': {
                'Drums': {
                    'fixed_midi_channel': 9
                },
                'Bass': {
                    'default_midi_channel_band_id': 'bass_frequencies'
                },
                'Guitar': {
                    'default_midi_channel_band_id': 'mid_frequencies'
                }
            },
            'midi_channel_assignment_bands': {
                'bass_frequencies': {'channel': 1},
                'mid_frequencies': {'channel': 3}
            }
        }

    @pytest.fixture
    def sample_substyle_config(self):
        """Create a sample substyle configuration."""
        return {
            'name': 'Test Style',
            'length_bars': 4,
            'chord_progression': ['I', 'IV', 'V', 'I'],
            'instrument_setup': [
                {
                    'instrument_id': 'Drums',
                    'patterns': {
                        'kick': [True, False, False, False, True, False, False, False,
                                True, False, False, False, True, False, False, False],
                        'snare': [False, False, False, False, True, False, False, False,
                                 False, False, False, False, True, False, False, False],
                        'closed_hat': [True, True, True, True, True, True, True, True,
                                      True, True, True, True, True, True, True, True]
                    }
                },
                {
                    'instrument_id': 'Bass',
                    'patterns': {}
                }
            ]
        }

    def test_generate_midi_creates_file(self, sample_config, sample_substyle_config, tmp_path):
        """Test that generate_midi creates a valid MIDI file."""
        output_file = tmp_path / "test_output.mid"

        generate_midi(
            filename=str(output_file),
            substyle_config=sample_substyle_config,
            chosen_instrument_ids=['Drums', 'Bass'],
            channel_map={'Drums': 9, 'Bass': 1},
            key_root=60,
            mode='ionian',
            bpm=120,
            cfg=sample_config
        )

        assert output_file.exists()
        # Verify it's a valid MIDI file
        pm = pretty_midi.PrettyMIDI(str(output_file))
        assert pm.get_tempo_changes()[0][0] == 120

    def test_generate_midi_includes_instruments(self, sample_config, sample_substyle_config, tmp_path):
        """Test that generated MIDI includes the specified instruments."""
        output_file = tmp_path / "test_instruments.mid"

        generate_midi(
            filename=str(output_file),
            substyle_config=sample_substyle_config,
            chosen_instrument_ids=['Drums', 'Bass'],
            channel_map={'Drums': 9, 'Bass': 1},
            key_root=60,
            mode='ionian',
            bpm=120,
            cfg=sample_config
        )

        pm = pretty_midi.PrettyMIDI(str(output_file))
        instrument_names = [inst.name for inst in pm.instruments]
        assert 'Drums' in instrument_names
        assert 'Bass' in instrument_names

    def test_generate_midi_drum_patterns(self, sample_config, sample_substyle_config, tmp_path):
        """Test that drum patterns are correctly applied."""
        output_file = tmp_path / "test_drums.mid"

        generate_midi(
            filename=str(output_file),
            substyle_config=sample_substyle_config,
            chosen_instrument_ids=['Drums'],
            channel_map={'Drums': 9},
            key_root=60,
            mode='ionian',
            bpm=120,
            cfg=sample_config
        )

        pm = pretty_midi.PrettyMIDI(str(output_file))
        drum_inst = next(inst for inst in pm.instruments if inst.is_drum)

        # Should have notes for kick, snare, and hi-hat
        note_pitches = set(note.pitch for note in drum_inst.notes)
        assert GM_DRUM_MAP['kick'] in note_pitches
        assert GM_DRUM_MAP['snare'] in note_pitches
        assert GM_DRUM_MAP['closed_hat'] in note_pitches

    def test_generate_midi_melodic_notes(self, sample_config, sample_substyle_config, tmp_path):
        """Test that melodic instruments have notes."""
        output_file = tmp_path / "test_melodic.mid"

        generate_midi(
            filename=str(output_file),
            substyle_config=sample_substyle_config,
            chosen_instrument_ids=['Bass', 'Guitar'],
            channel_map={'Bass': 1, 'Guitar': 3},
            key_root=60,
            mode='ionian',
            bpm=120,
            cfg=sample_config
        )

        pm = pretty_midi.PrettyMIDI(str(output_file))

        # Check that melodic instruments have notes
        for inst in pm.instruments:
            if not inst.is_drum:
                assert len(inst.notes) > 0

    def test_generate_midi_different_keys(self, sample_config, sample_substyle_config, tmp_path):
        """Test generation in different keys."""
        for key_root in [60, 62, 65, 67]:  # C, D, F, G
            output_file = tmp_path / f"test_key_{key_root}.mid"

            generate_midi(
                filename=str(output_file),
                substyle_config=sample_substyle_config,
                chosen_instrument_ids=['Bass'],
                channel_map={'Bass': 1},
                key_root=key_root,
                mode='ionian',
                bpm=120,
                cfg=sample_config
            )

            assert output_file.exists()

    def test_generate_midi_different_modes(self, sample_config, sample_substyle_config, tmp_path):
        """Test generation in different modes."""
        modes = ['ionian', 'dorian', 'phrygian', 'lydian', 'mixolydian', 'aeolian', 'locrian']

        for mode in modes:
            output_file = tmp_path / f"test_mode_{mode}.mid"

            generate_midi(
                filename=str(output_file),
                substyle_config=sample_substyle_config,
                chosen_instrument_ids=['Bass'],
                channel_map={'Bass': 1},
                key_root=60,
                mode=mode,
                bpm=120,
                cfg=sample_config
            )

            assert output_file.exists()

    def test_generate_midi_creates_output_directory(self, sample_config, sample_substyle_config, tmp_path):
        """Test that generate_midi creates output directory if it doesn't exist."""
        output_dir = tmp_path / "new_directory" / "nested"
        output_file = output_dir / "test.mid"

        generate_midi(
            filename=str(output_file),
            substyle_config=sample_substyle_config,
            chosen_instrument_ids=['Bass'],
            channel_map={'Bass': 1},
            key_root=60,
            mode='ionian',
            bpm=120,
            cfg=sample_config
        )

        assert output_dir.exists()
        assert output_file.exists()

    def test_generate_midi_note_velocities_vary(self, sample_config, sample_substyle_config, tmp_path):
        """Test that note velocities have variation for humanization."""
        output_file = tmp_path / "test_velocity.mid"

        # Set random seed for reproducibility
        import random
        random.seed(42)

        generate_midi(
            filename=str(output_file),
            substyle_config=sample_substyle_config,
            chosen_instrument_ids=['Bass'],
            channel_map={'Bass': 1},
            key_root=60,
            mode='ionian',
            bpm=120,
            cfg=sample_config
        )

        pm = pretty_midi.PrettyMIDI(str(output_file))
        bass_inst = next(inst for inst in pm.instruments if inst.name == 'Bass')

        velocities = [note.velocity for note in bass_inst.notes]
        # Check that we have variation in velocities
        assert len(set(velocities)) > 1  # More than one unique velocity


class TestGMDrumMap:
    """Tests for the GM_DRUM_MAP constant."""

    def test_drum_map_completeness(self):
        """Test that all expected drum parts are in the map."""
        expected_drums = ['kick', 'snare', 'closed_hat', 'open_hat', 'ride',
                         'crash', 'tom_low', 'tom_mid', 'tom_high',
                         'shaker', 'tambourine', 'clap']

        for drum in expected_drums:
            assert drum in GM_DRUM_MAP

    def test_drum_map_valid_midi_notes(self):
        """Test that all drum MIDI notes are valid."""
        for drum_name, midi_note in GM_DRUM_MAP.items():
            assert 0 <= midi_note <= 127
            assert isinstance(midi_note, int)


class TestInstrumentRanges:
    """Tests for the INSTRUMENT_RANGES constant."""

    def test_instrument_ranges_validity(self):
        """Test that all instrument ranges are valid."""
        for inst_name, (low, high) in INSTRUMENT_RANGES.items():
            assert 0 <= low <= 127
            assert 0 <= high <= 127
            assert low < high

    def test_instrument_ranges_coverage(self):
        """Test that common instruments have ranges defined."""
        expected_instruments = ['Bass', 'Guitar', 'Keys', 'Horns']

        for inst in expected_instruments:
            assert inst in INSTRUMENT_RANGES


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
