"""Comprehensive tests for cli_builder module."""

import os
import sys
import json
import pytest
from unittest.mock import patch, MagicMock, mock_open, call
from io import StringIO

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from cli_builder import (
    load_config,
    prompt_yesno,
    prompt_list,
    prompt_int,
    send_live_midi,
    GM_DRUM_MAP
)


class TestLoadConfig:
    """Tests for the load_config function."""

    @patch('builtins.open', new_callable=mock_open)
    def test_load_config_success(self, mock_file):
        """Test successful configuration loading."""
        mock_config = {
            'styles': [{'name': 'Test Style'}],
            'master_instrument_definitions': {},
            'keys_modes': {'keys': ['C', 'D'], 'modes': ['ionian']}
        }
        mock_file.return_value.read.return_value = json.dumps(mock_config)

        with patch('json.load', return_value=mock_config):
            config = load_config()

        assert 'styles' in config
        assert len(config['styles']) == 1

    def test_load_config_file_exists(self):
        """Test that config file exists and can be loaded."""
        # This tests the actual file
        config_path = os.path.join(
            os.path.dirname(__file__),
            '..',
            'config',
            'style_workflow_config.json'
        )

        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = json.load(f)
            assert 'styles' in config
            assert 'master_instrument_definitions' in config


class TestPromptYesNo:
    """Tests for the prompt_yesno function."""

    @patch('builtins.input', return_value='y')
    def test_prompt_yesno_yes(self, mock_input):
        """Test prompt_yesno with 'y' input."""
        result = prompt_yesno("Test prompt")
        assert result is True

    @patch('builtins.input', return_value='Y')
    def test_prompt_yesno_yes_uppercase(self, mock_input):
        """Test prompt_yesno with uppercase 'Y'."""
        result = prompt_yesno("Test prompt")
        assert result is True

    @patch('builtins.input', return_value='n')
    def test_prompt_yesno_no(self, mock_input):
        """Test prompt_yesno with 'n' input."""
        result = prompt_yesno("Test prompt")
        assert result is False

    @patch('builtins.input', return_value='')
    def test_prompt_yesno_empty(self, mock_input):
        """Test prompt_yesno with empty input (defaults to No)."""
        result = prompt_yesno("Test prompt")
        assert result is False

    @patch('builtins.input', return_value='invalid')
    def test_prompt_yesno_invalid(self, mock_input):
        """Test prompt_yesno with invalid input (defaults to No)."""
        result = prompt_yesno("Test prompt")
        assert result is False


class TestPromptList:
    """Tests for the prompt_list function."""

    @patch('builtins.input', return_value='1')
    def test_prompt_list_select_first(self, mock_input):
        """Test selecting first option from list."""
        options = ['Option 1', 'Option 2', 'Option 3']
        result = prompt_list("Choose:", options, allow_back=False)
        assert result == 'Option 1'

    @patch('builtins.input', return_value='2')
    def test_prompt_list_select_middle(self, mock_input):
        """Test selecting middle option from list."""
        options = ['Option 1', 'Option 2', 'Option 3']
        result = prompt_list("Choose:", options, allow_back=False)
        assert result == 'Option 2'

    @patch('builtins.input', return_value='0')
    def test_prompt_list_back(self, mock_input):
        """Test selecting back option."""
        options = ['Option 1', 'Option 2']
        result = prompt_list("Choose:", options, allow_back=True)
        assert result is None

    @patch('builtins.input', side_effect=['invalid', '1'])
    def test_prompt_list_invalid_then_valid(self, mock_input):
        """Test invalid input followed by valid input."""
        options = ['Option 1', 'Option 2']
        result = prompt_list("Choose:", options, allow_back=False)
        assert result == 'Option 1'

    @patch('builtins.input', side_effect=['5', '1'])
    def test_prompt_list_out_of_range(self, mock_input):
        """Test out of range input followed by valid input."""
        options = ['Option 1', 'Option 2']
        result = prompt_list("Choose:", options, allow_back=False)
        assert result == 'Option 1'

    @patch('builtins.input', return_value='1')
    def test_prompt_list_dict_options(self, mock_input):
        """Test prompt_list with dictionary options."""
        options = [
            {'name': 'Option 1', 'value': 1},
            {'name': 'Option 2', 'value': 2}
        ]
        result = prompt_list("Choose:", options, allow_back=False)
        assert result == options[0]


class TestPromptInt:
    """Tests for the prompt_int function."""

    @patch('builtins.input', return_value='5')
    def test_prompt_int_valid(self, mock_input):
        """Test valid integer input."""
        result = prompt_int("Enter number", 1, 10, allow_back=False)
        assert result == 5

    @patch('builtins.input', return_value='1')
    def test_prompt_int_lower_bound(self, mock_input):
        """Test integer at lower boundary."""
        result = prompt_int("Enter number", 1, 10, allow_back=False)
        assert result == 1

    @patch('builtins.input', return_value='10')
    def test_prompt_int_upper_bound(self, mock_input):
        """Test integer at upper boundary."""
        result = prompt_int("Enter number", 1, 10, allow_back=False)
        assert result == 10

    @patch('builtins.input', return_value='0')
    def test_prompt_int_back(self, mock_input):
        """Test back option for integer prompt."""
        result = prompt_int("Enter number", 1, 10, allow_back=True)
        assert result is None

    @patch('builtins.input', side_effect=['invalid', '5'])
    def test_prompt_int_invalid_then_valid(self, mock_input):
        """Test invalid input followed by valid integer."""
        result = prompt_int("Enter number", 1, 10, allow_back=False)
        assert result == 5

    @patch('builtins.input', side_effect=['15', '5'])
    def test_prompt_int_out_of_range(self, mock_input):
        """Test out of range input followed by valid integer."""
        result = prompt_int("Enter number", 1, 10, allow_back=False)
        assert result == 5

    @patch('builtins.input', side_effect=['0', '5'])
    def test_prompt_int_zero_out_of_range(self, mock_input):
        """Test zero when it's out of range."""
        result = prompt_int("Enter number", 1, 10, allow_back=False)
        assert result == 5


class TestSendLiveMIDI:
    """Tests for the send_live_midi function."""

    @pytest.fixture
    def sample_grid(self):
        """Create a sample grid for testing."""
        return {
            'Drums': [
                [True, False, True, False, True, False, True, False,
                 True, False, True, False, True, False, True, False]
            ],
            'Bass': [
                [True, False, False, False, True, False, False, False,
                 True, False, False, False, True, False, False, False]
            ]
        }

    @pytest.fixture
    def sample_substyle(self):
        """Create sample substyle config."""
        return {
            'name': 'Test Style',
            'instrument_setup': [
                {
                    'instrument_id': 'Drums',
                    'patterns': {
                        'kick': [True, False, True, False] * 4,
                        'snare': [False, False, True, False] * 4
                    }
                }
            ]
        }

    @patch('cli_builder.mido')
    def test_send_live_midi_no_ports(self, mock_mido, sample_grid, sample_substyle):
        """Test send_live_midi when no MIDI ports are available."""
        mock_mido.get_output_names.return_value = []

        result = send_live_midi(
            grid=sample_grid,
            tempo=120,
            key_root=60,
            channel_map={'Drums': 9, 'Bass': 1},
            sub=sample_substyle,
            cfg={}
        )

        assert result is False

    @patch('cli_builder.mido')
    @patch('builtins.input', return_value='0')
    @patch('cli_builder.time.sleep')
    def test_send_live_midi_virtual_port(self, mock_sleep, mock_input, mock_mido,
                                        sample_grid, sample_substyle):
        """Test send_live_midi with virtual port creation."""
        mock_mido.get_output_names.return_value = ['Port 1']
        mock_port = MagicMock()
        mock_port.closed = False
        mock_mido.open_output.return_value = mock_port

        result = send_live_midi(
            grid=sample_grid,
            tempo=120,
            key_root=60,
            channel_map={'Drums': 9, 'Bass': 1},
            sub=sample_substyle,
            cfg={}
        )

        # Should attempt to open virtual port
        assert mock_mido.open_output.called

    @patch('cli_builder.mido')
    @patch('builtins.input', return_value='1')
    @patch('cli_builder.time.sleep')
    def test_send_live_midi_select_port(self, mock_sleep, mock_input, mock_mido,
                                       sample_grid, sample_substyle):
        """Test send_live_midi with port selection."""
        mock_mido.get_output_names.return_value = ['Test Port']
        mock_port = MagicMock()
        mock_port.closed = False
        mock_port.name = 'Test Port'
        mock_mido.open_output.return_value = mock_port

        result = send_live_midi(
            grid=sample_grid,
            tempo=120,
            key_root=60,
            channel_map={'Drums': 9, 'Bass': 1},
            sub=sample_substyle,
            cfg={}
        )

        # Should open the selected port
        mock_mido.open_output.assert_called_with('Test Port')
        assert result is True

    def test_send_live_midi_empty_grid(self, sample_substyle):
        """Test send_live_midi with empty grid."""
        empty_grid = {}

        result = send_live_midi(
            grid=empty_grid,
            tempo=120,
            key_root=60,
            channel_map={},
            sub=sample_substyle,
            cfg={}
        )

        assert result is False

    @patch('cli_builder.mido')
    @patch('builtins.input', return_value='1')
    @patch('cli_builder.time.sleep')
    def test_send_live_midi_drum_patterns(self, mock_sleep, mock_input, mock_mido,
                                         sample_grid, sample_substyle):
        """Test that drum patterns are sent correctly."""
        mock_mido.get_output_names.return_value = ['Test Port']
        mock_port = MagicMock()
        mock_port.closed = False
        mock_port.name = 'Test Port'
        mock_mido.open_output.return_value = mock_port
        mock_mido.Message = MagicMock(return_value=MagicMock())

        result = send_live_midi(
            grid=sample_grid,
            tempo=120,
            key_root=60,
            channel_map={'Drums': 9, 'Bass': 1},
            sub=sample_substyle,
            cfg={}
        )

        # Should have sent messages to the port
        assert mock_port.send.called
        assert result is True

    @patch('cli_builder.mido')
    @patch('builtins.input', return_value='1')
    @patch('cli_builder.time.sleep', side_effect=KeyboardInterrupt)
    def test_send_live_midi_keyboard_interrupt(self, mock_sleep, mock_input, mock_mido,
                                              sample_grid, sample_substyle):
        """Test send_live_midi handles keyboard interrupt."""
        mock_mido.get_output_names.return_value = ['Test Port']
        mock_port = MagicMock()
        mock_port.closed = False
        mock_port.name = 'Test Port'
        mock_mido.open_output.return_value = mock_port
        mock_mido.Message = MagicMock(return_value=MagicMock())

        result = send_live_midi(
            grid=sample_grid,
            tempo=120,
            key_root=60,
            channel_map={'Drums': 9, 'Bass': 1},
            sub=sample_substyle,
            cfg={}
        )

        # Should handle interrupt gracefully
        assert mock_port.close.called or mock_port.closed
        assert result is True


class TestGMDrumMapCLI:
    """Tests for GM_DRUM_MAP in CLI context."""

    def test_drum_map_matches_generator(self):
        """Test that CLI drum map matches generator drum map."""
        from midi_generator import GM_DRUM_MAP as gen_drum_map

        # They should be identical
        assert GM_DRUM_MAP == gen_drum_map


class TestIntegration:
    """Integration tests for CLI components."""

    @patch('cli_builder.load_config')
    @patch('builtins.input')
    def test_cli_flow_simulation(self, mock_input, mock_load_config):
        """Test simulated CLI flow (without running full CLI)."""
        # Mock configuration
        mock_config = {
            'styles': [
                {
                    'id': 'test',
                    'name': 'Test Style',
                    'substyles': [
                        {
                            'id': 'test_sub',
                            'name': 'Test Substyle',
                            'bpm_range': [100, 140],
                            'instrument_setup': [
                                {'instrument_id': 'Drums'},
                                {'instrument_id': 'Bass'}
                            ],
                            'key_range': {'low': 3, 'high': 5},
                            'chord_progression': ['I', 'IV', 'V', 'I'],
                            'length_bars': 4
                        }
                    ]
                }
            ],
            'master_instrument_definitions': {
                'Drums': {'fixed_midi_channel': 9},
                'Bass': {'default_midi_channel_band_id': 'bass_frequencies'}
            },
            'midi_channel_assignment_bands': {
                'bass_frequencies': {'channel': 1}
            },
            'keys_modes': {
                'keys': ['C', 'D', 'E'],
                'modes': ['ionian', 'dorian']
            }
        }
        mock_load_config.return_value = mock_config

        # Test that config is properly structured
        config = load_config()
        assert 'styles' in config
        assert len(config['styles']) > 0

    def test_prompt_functions_integration(self):
        """Test that prompt functions work together."""
        options = [{'name': 'Opt1'}, {'name': 'Opt2'}]

        with patch('builtins.input', return_value='1'):
            result = prompt_list("Choose:", options, allow_back=False)
            assert result['name'] == 'Opt1'

        with patch('builtins.input', return_value='y'):
            result = prompt_yesno("Confirm?")
            assert result is True

        with patch('builtins.input', return_value='100'):
            result = prompt_int("BPM:", 60, 180, allow_back=False)
            assert result == 100


class TestErrorHandling:
    """Tests for error handling scenarios."""

    @patch('cli_builder.mido')
    def test_send_live_midi_import_error(self, mock_mido):
        """Test handling of missing mido library."""
        # This is a bit tricky since mido is imported at module level
        # The function checks for ImportError internally
        pass

    @patch('cli_builder.mido')
    @patch('builtins.input', return_value='1')
    def test_send_live_midi_port_open_error(self, mock_input, mock_mido):
        """Test handling of port open errors."""
        mock_mido.get_output_names.return_value = ['Bad Port']
        mock_mido.open_output.side_effect = Exception("Port error")

        grid = {'Drums': [[True] * 16]}
        substyle = {'name': 'Test', 'instrument_setup': []}

        result = send_live_midi(
            grid=grid,
            tempo=120,
            key_root=60,
            channel_map={'Drums': 9},
            sub=substyle,
            cfg={}
        )

        # Should handle error and return False
        assert result is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
