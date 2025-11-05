import pretty_midi
import os

GM_DRUM_MAP = {
    "kick": 36, "snare": 38, "closed_hat": 42, "open_hat": 46,
    "ride": 51, "crash": 49, "tom_low": 45, "tom_mid": 48,
    "tom_high": 50, "shaker": 70, "tambourine": 54, "clap": 39
}

INSTRUMENT_RANGES = {
    "Bass": (28, 52),   # E1–E3
    "Guitar": (40, 76), # E2–E5 (Adjusted typical range)
    "Keys": (21, 108),  # A0–C8
    "Horns": (54, 86),  # F#3–D6 (Adjusted typical range for section)
    "Horn Section": (54, 86),
    "Pads": (48, 78),   # C3–F#5
    "Lead": (60, 96),   # C4–C7
    "Vocals": (48, 72)  # C3-C5 (Example, highly variable)
    # Add other instruments from INSTRUMENT_PROGRAMS if they have specific ranges
}

def clamp_pitch(pitch, low, high):
    while pitch < low:
        pitch += 12
    while pitch > high:
        pitch -= 12
    return pitch

def chord_to_pitches(chord_symbol, key_root_midi, mode_name):
    scale_intervals_map = { # Intervals from tonic for major scale based modes
        "ionian": [0, 2, 4, 5, 7, 9, 11],
        "dorian": [0, 2, 3, 5, 7, 9, 10],
        "phrygian": [0, 1, 3, 5, 7, 8, 10],
        "lydian": [0, 2, 4, 6, 7, 9, 11],
        "mixolydian": [0, 2, 4, 5, 7, 9, 10],
        "aeolian": [0, 2, 3, 5, 7, 8, 10],
        "locrian": [0, 1, 3, 5, 6, 8, 10]
    }
    
    current_scale_intervals = scale_intervals_map.get(mode_name.lower(), scale_intervals_map["ionian"])

    roman_to_degree = { 
        'I': 0, 'II': 1, 'III': 2, 'IV': 3, 'V': 4, 'VI': 5, 'VII': 6,
        'i': 0, 'ii': 1, 'iii': 2, 'iv': 3, 'v': 4, 'vi': 5, 'vii': 6
    }
    
    degree_char = chord_symbol.upper().replace('M', '').replace('7', '').replace('DIM','').replace('AUG','')
    degree_index = roman_to_degree.get(degree_char, 0)
    
    chord_root_offset = current_scale_intervals[degree_index % 7]
    
    scale_notes = [(key_root_midi + interval) for interval in current_scale_intervals]

    chord_root_note_in_scale = scale_notes[degree_index % 7]

    base_pitch = key_root_midi + chord_root_offset
    
    is_major_chord = degree_char in ['I', 'IV', 'V']
    
    third_interval = 4 if is_major_chord else 3
    fifth_interval = 7

    pitches = [base_pitch, base_pitch + third_interval, base_pitch + fifth_interval]
    return pitches

def apply_drum_pattern(inst, beats, role, beat_dur, velocity=100):
    if role not in GM_DRUM_MAP:
        return
    note_num = GM_DRUM_MAP[role]
    for beat_time in beats:
        time_per_step = (beat_dur * 4) / 16
        t0 = (beat_time - 1) * time_per_step
        t1 = t0 + (time_per_step * 0.5)
        inst.notes.append(pretty_midi.Note(velocity, note_num, t0, t1))

def generate_midi(filename, substyle_config, chosen_instrument_ids, channel_map, key_root, mode, bpm, cfg):
    """
    Generate a MIDI file from the given configuration.

    Args:
        filename: Output file path
        substyle_config: Substyle configuration dict
        chosen_instrument_ids: List of instrument IDs to include
        channel_map: Dict mapping instrument IDs to MIDI channels
        key_root: MIDI note number for the key root
        mode: Mode name (e.g., 'ionian', 'dorian')
        bpm: Tempo in beats per minute
        cfg: Full configuration dict
    """
    import random

    pm = pretty_midi.PrettyMIDI(initial_tempo=float(bpm))
    beat_dur = 60.0 / float(bpm)

    master_instrument_defs = cfg.get('master_instrument_definitions', {})

    # Get instrument setup from substyle config
    instrument_setups = {}
    for item in substyle_config.get("instrument_setup", []):
        if item.get("instrument_id") in chosen_instrument_ids:
            instrument_setups[item["instrument_id"]] = item

    # Handle Drums
    if 'Drums' in chosen_instrument_ids and 'Drums' in instrument_setups:
        drum_config = instrument_setups['Drums']
        drum_inst = pretty_midi.Instrument(program=0, is_drum=True, name="Drums")

        drum_patterns = drum_config.get('patterns', {})
        num_bars = substyle_config.get('length_bars', 8)

        for bar_idx in range(num_bars):
            bar_start_time = bar_idx * 4 * beat_dur
            for drum_part_name, pattern_array in drum_patterns.items():
                if drum_part_name not in GM_DRUM_MAP:
                    continue
                note_num = GM_DRUM_MAP[drum_part_name]
                time_per_16th_step = beat_dur / 4.0

                if isinstance(pattern_array, list):
                    for t, hit in enumerate(pattern_array):
                        if hit:
                            t0 = bar_start_time + t * time_per_16th_step
                            t1 = t0 + (time_per_16th_step * 0.5)
                            velocity = random.randint(90, 110)  # Slight velocity variation
                            drum_inst.notes.append(pretty_midi.Note(velocity, note_num, t0, t1))

        if drum_inst.notes:
            pm.instruments.append(drum_inst)

    # Get chord progression
    chords = substyle_config.get('chord_progression', ["I"])
    num_bars_melodic = substyle_config.get('length_bars', 8)

    # Get default MIDI programs for instruments
    default_programs = {
        'Bass': 33,  # Acoustic Bass
        'Guitar': 24,  # Acoustic Guitar (nylon)
        'Keys': 0,  # Acoustic Grand Piano
        'Horns': 64,  # Soprano Sax
        'Horn Section': 61,  # Brass Section
        'Vocals': 52,  # Choir Aahs
        'Synth': 80,  # Square Lead
        'Pads': 88,  # New Age Pad
        'FX': 96  # FX 1 (rain)
    }

    # Handle melodic instruments
    for inst_id in chosen_instrument_ids:
        if inst_id == 'Drums':
            continue

        if inst_id not in channel_map:
            continue

        channel = channel_map[inst_id]
        program = default_programs.get(inst_id, 0)

        inst_obj = pretty_midi.Instrument(program=program, name=inst_id)
        low_range, high_range = INSTRUMENT_RANGES.get(inst_id, (0, 127))

        for bar_idx in range(num_bars_melodic):
            current_chord_symbol = chords[bar_idx % len(chords)]
            pitches_for_chord = chord_to_pitches(current_chord_symbol, key_root, mode)

            bar_start_time = bar_idx * 4 * beat_dur

            # Generate notes with rhythm variations
            # Create 4 quarter notes per bar with some variation
            num_notes_in_bar = random.choice([4, 8, 16])  # Quarter, eighth, or sixteenth notes
            note_duration = (4 * beat_dur) / num_notes_in_bar

            for note_idx in range(num_notes_in_bar):
                # Probabilistically decide if we play a note (creates rhythmic variation)
                if random.random() > 0.3:  # 70% chance of playing
                    # Select a pitch from the chord
                    pitch = random.choice(pitches_for_chord)
                    # Occasionally add octave variation
                    if random.random() > 0.7:
                        pitch += 12 * random.choice([-1, 1])

                    clamped_pitch = clamp_pitch(pitch, low_range, high_range)

                    # Add velocity variation (humanization)
                    velocity = random.randint(65, 95)

                    # Calculate timing with slight variation
                    note_start = bar_start_time + (note_idx * note_duration)
                    note_end = note_start + (note_duration * random.uniform(0.7, 0.95))

                    note = pretty_midi.Note(
                        velocity=velocity,
                        pitch=clamped_pitch,
                        start=note_start,
                        end=note_end
                    )
                    inst_obj.notes.append(note)

        if inst_obj.notes:
            pm.instruments.append(inst_obj)

    output_dir = os.path.dirname(filename)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    pm.write(filename)
    print(f"✔ MIDI file generated: {filename}")
    print(f"→ Full path: {os.path.abspath(filename)}")