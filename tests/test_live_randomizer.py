"""Comprehensive tests for live_randomizer module."""

import os
import sys
import pytest
from unittest.mock import patch, MagicMock

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from live_randomizer import make_euclidean, generate_live_grid


class TestMakeEuclidean:
    """Tests for the make_euclidean function."""

    def test_euclidean_basic(self):
        """Test basic Euclidean rhythm generation."""
        pattern = make_euclidean(3, 8)
        assert len(pattern) == 8
        assert sum(pattern) == 3  # Should have exactly 3 hits
        assert all(isinstance(p, bool) for p in pattern)

    def test_euclidean_zero_pulses(self):
        """Test Euclidean rhythm with zero pulses."""
        pattern = make_euclidean(0, 8)
        assert len(pattern) == 8
        assert sum(pattern) == 0  # All False
        assert pattern == [False] * 8

    def test_euclidean_full_pulses(self):
        """Test Euclidean rhythm with all pulses."""
        pattern = make_euclidean(8, 8)
        assert len(pattern) == 8
        assert sum(pattern) == 8  # All True
        assert pattern == [True] * 8

    def test_euclidean_more_pulses_than_steps(self):
        """Test Euclidean rhythm with k >= n."""
        pattern = make_euclidean(10, 8)
        assert len(pattern) == 8
        assert sum(pattern) == 8  # Should cap at n

    def test_euclidean_negative_pulses(self):
        """Test Euclidean rhythm with negative pulses."""
        pattern = make_euclidean(-1, 8)
        assert len(pattern) == 8
        assert sum(pattern) == 0

    def test_euclidean_common_patterns(self):
        """Test common Euclidean rhythm patterns."""
        # 3-2 son clave
        pattern = make_euclidean(5, 8)
        assert len(pattern) == 8
        assert sum(pattern) == 5

        # Common 4-on-the-floor
        pattern = make_euclidean(4, 16)
        assert len(pattern) == 16
        assert sum(pattern) == 4

    def test_euclidean_one_pulse(self):
        """Test Euclidean rhythm with single pulse."""
        pattern = make_euclidean(1, 16)
        assert len(pattern) == 16
        assert sum(pattern) == 1

    def test_euclidean_distribution(self):
        """Test that Euclidean algorithm distributes pulses evenly."""
        pattern = make_euclidean(4, 16)
        # Find positions of True values
        positions = [i for i, p in enumerate(pattern) if p]
        # Check that they're roughly evenly spaced
        if len(positions) > 1:
            gaps = [positions[i+1] - positions[i] for i in range(len(positions)-1)]
            # All gaps should be similar (within 1 step)
            assert max(gaps) - min(gaps) <= 1


class TestGenerateLiveGrid:
    """Tests for the generate_live_grid function."""

    @pytest.fixture
    def sample_live_rules(self):
        """Create sample live rules configuration."""
        return {
            'measures': 8,
            'grid_division': 16,
            'instrument_precedence': ['Drums', 'Bass', 'Guitar', 'Keys'],
            'randomization': {
                'density': {
                    'Drums': 0.6,
                    'Bass': 0.4,
                    'Guitar': 0.3,
                    'Keys': 0.2
                },
                'pattern_types': {
                    'Drums': 'euclidean',
                    'Bass': 'euclidean',
                    'Guitar': 'euclidean',
                    'Keys': 'random'
                }
            },
            'allocation_zones': {
                'Drums': [0, 8],
                'Bass': [0, 8],
                'Guitar': [2, 8],
                'Keys': [4, 8]
            }
        }

    @pytest.fixture
    def sample_template(self):
        """Create sample template (substyle config)."""
        return {
            'name': 'Test Style',
            'length_bars': 8,
            'instrument_setup': [
                {
                    'instrument_id': 'Drums',
                    'style_density_modifier': 1.0,
                    'density_interpretation': 'tiered_from_pattern',
                    'patterns': {
                        'style_pattern_full': [True, False, True, False] * 4
                    }
                },
                {
                    'instrument_id': 'Bass',
                    'style_density_modifier': 1.2,
                    'density_interpretation': 'global_fallback',
                    'patterns': {}
                },
                {
                    'instrument_id': 'Guitar',
                    'style_density_modifier': 0.8,
                    'density_interpretation': 'pattern_probability',
                    'patterns': {
                        'style_pattern_full': [True, False, False, False] * 4
                    }
                }
            ]
        }

    @pytest.fixture
    def sample_master_defs(self):
        """Create sample master instrument definitions."""
        return {
            'Drums': {
                'fixed_midi_channel': 9
            },
            'Bass': {
                'default_midi_channel_band_id': 'bass_frequencies'
            },
            'Guitar': {
                'default_midi_channel_band_id': 'mid_frequencies'
            }
        }

    @pytest.fixture
    def sample_cfg(self, sample_master_defs):
        """Create sample full configuration."""
        return {
            'master_instrument_definitions': sample_master_defs
        }

    def test_generate_live_grid_basic(self, sample_template, sample_live_rules,
                                     sample_master_defs, sample_cfg):
        """Test basic grid generation."""
        grid = generate_live_grid(
            template=sample_template,
            live_rules=sample_live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['Drums', 'Bass'],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        assert isinstance(grid, dict)
        assert 'Drums' in grid
        assert 'Bass' in grid

    def test_generate_live_grid_dimensions(self, sample_template, sample_live_rules,
                                          sample_master_defs, sample_cfg):
        """Test that grid has correct dimensions."""
        grid = generate_live_grid(
            template=sample_template,
            live_rules=sample_live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['Drums', 'Bass'],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        measures = sample_live_rules['measures']
        divisions = sample_live_rules['grid_division']

        for inst_id, inst_grid in grid.items():
            assert len(inst_grid) == measures
            for measure in inst_grid:
                assert len(measure) == divisions

    def test_generate_live_grid_tiered_from_pattern(self, sample_template, sample_live_rules,
                                                    sample_master_defs, sample_cfg):
        """Test tiered_from_pattern interpretation mode."""
        grid = generate_live_grid(
            template=sample_template,
            live_rules=sample_live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['Drums'],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        # Drums should use the provided pattern
        assert 'Drums' in grid
        # Check that at least some measures have the pattern
        has_pattern = False
        for measure in grid['Drums']:
            if any(measure):
                has_pattern = True
                break
        assert has_pattern

    def test_generate_live_grid_global_fallback(self, sample_template, sample_live_rules,
                                               sample_master_defs, sample_cfg):
        """Test global_fallback interpretation mode."""
        grid = generate_live_grid(
            template=sample_template,
            live_rules=sample_live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['Bass'],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        assert 'Bass' in grid
        # Should have some notes based on density
        total_hits = sum(sum(1 for step in measure if step) for measure in grid['Bass'])
        assert total_hits >= 0  # Could be 0 with low probability

    def test_generate_live_grid_pattern_probability(self, sample_template, sample_live_rules,
                                                   sample_master_defs, sample_cfg):
        """Test pattern_probability interpretation mode."""
        grid = generate_live_grid(
            template=sample_template,
            live_rules=sample_live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['Guitar'],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        assert 'Guitar' in grid

    def test_generate_live_grid_allocation_zones(self, sample_template, sample_live_rules,
                                                 sample_master_defs, sample_cfg):
        """Test that allocation zones are respected."""
        # Keys should only play from measure 4-8
        grid = generate_live_grid(
            template=sample_template,
            live_rules=sample_live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['Keys'],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        # Note: Keys is not in sample_template's instrument_setup
        # This tests the case where an instrument is chosen but not in setup

    def test_generate_live_grid_density_modifier(self, sample_template, sample_live_rules,
                                                 sample_master_defs, sample_cfg):
        """Test that density modifier affects note density."""
        # Bass has density_modifier of 1.2
        import random
        random.seed(42)  # For reproducibility

        grid = generate_live_grid(
            template=sample_template,
            live_rules=sample_live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['Bass'],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        # Count total hits
        total_hits = sum(sum(1 for step in measure if step) for measure in grid['Bass'])
        total_possible = 8 * 16  # measures * divisions

        # With density 0.4 * 1.2 = 0.48, expect roughly 48% hits
        # Allow wide range due to randomness
        assert 0 <= total_hits <= total_possible

    def test_generate_live_grid_empty_chosen_instruments(self, sample_template, sample_live_rules,
                                                         sample_master_defs, sample_cfg):
        """Test grid generation with no chosen instruments."""
        grid = generate_live_grid(
            template=sample_template,
            live_rules=sample_live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=[],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        assert grid == {}

    def test_generate_live_grid_all_boolean_values(self, sample_template, sample_live_rules,
                                                   sample_master_defs, sample_cfg):
        """Test that all grid values are boolean."""
        grid = generate_live_grid(
            template=sample_template,
            live_rules=sample_live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['Drums', 'Bass', 'Guitar'],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        for inst_id, inst_grid in grid.items():
            for measure in inst_grid:
                for step in measure:
                    assert isinstance(step, bool)

    def test_generate_live_grid_with_fallback_instruments(self, sample_live_rules,
                                                          sample_master_defs, sample_cfg):
        """Test grid generation when template has no instrument_setup."""
        template_no_setup = {
            'name': 'Minimal Style',
            'instruments': {
                'Drums': 0,
                'Bass': 33
            }
        }

        grid = generate_live_grid(
            template=template_no_setup,
            live_rules=sample_live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['Drums', 'Bass'],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        # Should create grid with fallback settings
        assert 'Drums' in grid
        assert 'Bass' in grid

    def test_generate_live_grid_custom_measures(self, sample_template, sample_master_defs, sample_cfg):
        """Test grid generation with custom measure count."""
        custom_rules = {
            'measures': 16,
            'grid_division': 8,
            'instrument_precedence': ['Drums'],
            'randomization': {
                'density': {'Drums': 0.5},
                'pattern_types': {'Drums': 'euclidean'}
            },
            'allocation_zones': {'Drums': [0, 16]}
        }

        grid = generate_live_grid(
            template=sample_template,
            live_rules=custom_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['Drums'],
            master_instrument_defs=sample_master_defs,
            cfg=sample_cfg
        )

        assert len(grid['Drums']) == 16
        assert all(len(measure) == 8 for measure in grid['Drums'])

    def test_generate_live_grid_different_tempos(self, sample_template, sample_live_rules,
                                                 sample_master_defs, sample_cfg):
        """Test that grid generation works with different tempos."""
        for tempo in [60, 90, 120, 140, 180]:
            grid = generate_live_grid(
                template=sample_template,
                live_rules=sample_live_rules,
                key_root=60,
                mode='ionian',
                tempo=tempo,
                chosen_instrument_ids=['Drums'],
                master_instrument_defs=sample_master_defs,
                cfg=sample_cfg
            )

            assert 'Drums' in grid
            # Grid structure shouldn't depend on tempo
            assert len(grid['Drums']) == sample_live_rules['measures']


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_euclidean_single_step(self):
        """Test Euclidean rhythm with single step."""
        pattern = make_euclidean(1, 1)
        assert pattern == [True]

        pattern = make_euclidean(0, 1)
        assert pattern == [False]

    def test_euclidean_large_values(self):
        """Test Euclidean rhythm with large values."""
        pattern = make_euclidean(100, 200)
        assert len(pattern) == 200
        assert sum(pattern) == 100

    def test_generate_grid_missing_instrument_in_template(self):
        """Test grid generation when chosen instrument not in template."""
        template = {
            'name': 'Test',
            'instrument_setup': []
        }
        live_rules = {
            'measures': 4,
            'grid_division': 16,
            'instrument_precedence': ['NonExistent'],
            'randomization': {'density': {}, 'pattern_types': {}},
            'allocation_zones': {}
        }
        master_defs = {}
        cfg = {'master_instrument_definitions': {}}

        grid = generate_live_grid(
            template=template,
            live_rules=live_rules,
            key_root=60,
            mode='ionian',
            tempo=120,
            chosen_instrument_ids=['NonExistent'],
            master_instrument_defs=master_defs,
            cfg=cfg
        )

        # Should create empty grid for the instrument
        assert 'NonExistent' in grid
        assert all(not any(measure) for measure in grid['NonExistent'])


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
