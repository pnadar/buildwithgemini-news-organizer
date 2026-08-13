# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import base64
import io
import json
import math
import random
import struct
import wave
from typing import Dict, Any, List

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types


MODEL = "gemini-3.6-flash"

# Base Sa frequencies for different Bansuri keys
BANSURI_KEY_SA_HZ = {
    "g natural": 392.00,  # G4
    "c medium": 261.63,   # C4
    "e bass": 164.81,     # E3
    "a bass": 220.00,     # A3
    "f natural": 349.23,  # F4
    "d natural": 293.66,  # D4
}

# Relative semitone intervals from Sa
SWARA_SEMITONES = {
    ".P": -7,
    ".D": -5,
    ".N": -2,
    "S": 0,
    "r": 1,
    "R": 2,
    "g": 3,
    "G": 4,
    "m": 5,
    "M'": 6,
    "P": 7,
    "d": 8,
    "D": 9,
    "n": 10,
    "N": 11,
    "S'": 12,
    "R'": 14,
    "G'": 16,
}

# Reference dictionary of Indian Classical Taals
TAAL_DATA = {
    "teental": {
        "name": "Teental (Tintal)",
        "matras": 16,
        "vibhags": [4, 4, 4, 4],
        "tali": [1, 5, 13],
        "khali": [9],
        "bols": ["Dha", "Dhin", "Dhin", "Dha", "Dha", "Dhin", "Dhin", "Dha", "Dha", "Tin", "Tin", "Ta", "Ta", "Dhin", "Dhin", "Dha"]
    },
    "keharwa": {
        "name": "Keharwa",
        "matras": 8,
        "vibhags": [4, 4],
        "tali": [1],
        "khali": [5],
        "bols": ["Dha", "Ge", "Na", "Ti", "Na", "Ka", "Dhi", "Na"]
    },
    "dadra": {
        "name": "Dadra",
        "matras": 6,
        "vibhags": [3, 3],
        "tali": [1],
        "khali": [4],
        "bols": ["Dha", "Dhin", "Na", "Dha", "Tin", "Na"]
    },
    "jhaptal": {
        "name": "Jhaptal",
        "matras": 10,
        "vibhags": [2, 3, 2, 3],
        "tali": [1, 3, 8],
        "khali": [6],
        "bols": ["Dhi", "Na", "Dhi", "Dhi", "Na", "Ti", "Na", "Dhi", "Dhi", "Na"]
    },
    "rupak": {
        "name": "Rupak",
        "matras": 7,
        "vibhags": [3, 2, 2],
        "tali": [4, 6],
        "khali": [1],
        "bols": ["Tin", "Tin", "Na", "Dhin", "Na", "Dhin", "Na"]
    },
    "ektaal": {
        "name": "Ektaal",
        "matras": 12,
        "vibhags": [2, 2, 2, 2, 2, 2],
        "tali": [1, 5, 9, 11],
        "khali": [3, 7],
        "bols": ["Dhin", "Dhin", "DhaGe", "TirKiT", "Tu", "Na", "Kat", "Ta", "DhaGe", "TirKiT", "Dhi", "Na"]
    }
}

RAGA_SWARAS = {
    "yaman": ["S", "R", "G", "M'", "P", "D", "N"],  # Teevra Ma
    "bhairavi": ["S", "r", "g", "m", "P", "d", "n"], # Komal r, g, d, n
    "bhopali": ["S", "R", "G", "P", "D"],             # Pentatonic (Audav)
    "kafi": ["S", "R", "g", "m", "P", "D", "n"],
    "bairagi": ["S", "r", "m", "P", "n"],
    "desh": ["S", "R", "m", "P", "N", "S'", "n", "D", "P", "m", "G", "R", "S"]
}


def play_bansuri_notes(swara_notes: str, tempo_bpm: int = 90, flute_key: str = "G Natural") -> str:
    """Synthesizes and plays audio sound for any sequence of Bansuri swara notes on a specified Bansuri flute key.

    Args:
        swara_notes: Space-separated swara notes (e.g. "S R G M' P D N S'" or "S R G P D S'").
        tempo_bpm: Tempo in Beats Per Minute determining the length of each note.
        flute_key: Key of the Bansuri flute ('G Natural', 'C Medium', 'E Bass', 'A Bass', 'F Natural', 'D Natural').

    Returns:
        JSON string with note frequency details and an embedded HTML5 WAV audio player.
    """
    key_clean = flute_key.strip().lower()
    sa_hz = BANSURI_KEY_SA_HZ.get(key_clean, BANSURI_KEY_SA_HZ["g natural"])

    raw_notes = swara_notes.replace(",", " ").replace("-", " ").split()
    sample_rate = 22050
    beat_duration = 60.0 / max(30, min(240, tempo_bpm))
    
    audio_frames = bytearray()
    processed_notes = []

    for raw in raw_notes:
        clean_note = raw.replace("~", "").replace("(S)", "").replace("m/", "").replace("->P", "").replace("->", "")
        semitones = SWARA_SEMITONES.get(clean_note, 0)
        freq = sa_hz * (2.0 ** (semitones / 12.0))

        note_samples = int(sample_rate * beat_duration)
        attack_samples = int(0.08 * sample_rate)
        decay_samples = int(0.08 * sample_rate)

        for i in range(note_samples):
            t = i / sample_rate
            
            # Envelope (ADSR)
            envelope = 1.0
            if i < attack_samples:
                envelope = i / attack_samples
            elif i > note_samples - decay_samples:
                envelope = (note_samples - i) / decay_samples

            # Warm Bansuri flute overtone series
            val = (
                0.80 * math.sin(2 * math.pi * freq * t) +
                0.15 * math.sin(2 * math.pi * (2 * freq) * t) +
                0.05 * math.sin(2 * math.pi * (3 * freq) * t)
            )
            
            # Subtle breath noise
            noise = (random.random() - 0.5) * 0.025
            sample_val = int((val + noise) * envelope * 12000)
            
            sample_val = max(-32768, min(32767, sample_val))
            audio_frames.extend(struct.pack("<h", sample_val))

        processed_notes.append({
            "swara": clean_note,
            "frequency_hz": round(freq, 2),
            "duration_sec": round(beat_duration, 2)
        })

    # Encode to WAV format in memory
    wav_io = io.BytesIO()
    with wave.open(wav_io, "wb") as wav_file:
        wav_io_file: wave.Wave_write = wav_file
        wav_io_file.setnchannels(1)
        wav_io_file.setsampwidth(2)
        wav_io_file.setframerate(sample_rate)
        wav_io_file.writeframes(audio_frames)

    wav_bytes = wav_io.getvalue()
    b64_audio = base64.b64encode(wav_bytes).decode("ascii")
    audio_html = f'<audio controls src="data:audio/wav;base64,{b64_audio}"></audio>'

    return json.dumps({
        "instrument": f"Bansuri Flute ({flute_key.title()} Key, Tonic Sa = {round(sa_hz, 1)} Hz)",
        "swaras_played": swara_notes,
        "notes": processed_notes,
        "total_duration_sec": round(len(processed_notes) * beat_duration, 2),
        "audio_player_html": audio_html,
        "message": f"Sound generated for {len(processed_notes)} Bansuri notes on {flute_key.title()} flute."
    }, indent=2)


def explain_taal_structure(taal_name: str) -> str:
    """Explains the rhythm structure of an Indian classical Taal (rhythm cycle).

    Args:
        taal_name: Name of the Taal (e.g., 'teental', 'keharwa', 'dadra', 'jhaptal', 'rupak', 'ektaal').

    Returns:
        JSON string containing matra count, vibhag structure, Tali/Khali markings, and Tabla bols.
    """
    key = taal_name.strip().lower().replace(" ", "").replace("-", "")
    if key in TAAL_DATA:
        return json.dumps(TAAL_DATA[key], indent=2)
    
    # Fallback search
    for k, v in TAAL_DATA.items():
        if k in key or key in k:
            return json.dumps(v, indent=2)
            
    return json.dumps({
        "error": f"Taal '{taal_name}' not found. Supported Taals: {list(TAAL_DATA.keys())}"
    })


def generate_bansuri_rhythm(taal_name: str = "teental", tempo_bpm: int = 90, raga_name: str = "yaman", num_cycles: int = 2) -> str:
    """Generates a synchronized rhythm (Taal) and Bansuri swara melody composition.

    Args:
        taal_name: The Taal cycle to use (default 'teental').
        tempo_bpm: Tempo in Beats Per Minute (BPM), e.g. 60 (Vilambit/Slow), 90 (Madhyalaya/Medium), 140 (Drut/Fast).
        raga_name: The Raga scale for Bansuri swaras (e.g. 'yaman', 'bhairavi', 'bhopali', 'kafi', 'bairagi', 'desh').
        num_cycles: Number of rhythm cycles (Avartans) to generate.

    Returns:
        JSON string containing the beat breakdown, Tabla bols, and synchronized Bansuri swara notation.
    """
    key = taal_name.strip().lower().replace(" ", "").replace("-", "")
    taal = TAAL_DATA.get(key, TAAL_DATA["teental"])
    
    r_key = raga_name.strip().lower()
    swaras = RAGA_SWARAS.get(r_key, RAGA_SWARAS["yaman"])

    cycles = []
    all_swara_notes = []
    for cycle_num in range(1, num_cycles + 1):
        matra_beats = []
        for matra_idx in range(1, taal["matras"] + 1):
            bol = taal["bols"][(matra_idx - 1) % len(taal["bols"])]
            
            # Select Bansuri swara accent
            swara_note = random.choice(swaras)
            all_swara_notes.append(swara_note)

            # Add ornamentation (meend / gamak / kan) randomly
            if random.random() < 0.25:
                ornament = random.choice(["~", "(S)", "m/", "->P"])
                flute_phrase = f"{swara_note}{ornament}"
            else:
                flute_phrase = swara_note

            # Mark Sam / Tali / Khali
            status = "Sam (+)" if matra_idx == 1 else ("Khali (0)" if matra_idx in taal["khali"] else "Tali")

            matra_beats.append({
                "matra": matra_idx,
                "tabla_bol": bol,
                "bansuri_swara": flute_phrase,
                "beat_type": status
            })
            
        cycles.append({
            "cycle": cycle_num,
            "beats": matra_beats
        })

    result = {
        "composition_title": f"Bansuri Composition in Raga {raga_name.capitalize()} set to {taal['name']}",
        "tempo_bpm": tempo_bpm,
        "laya": "Vilambit (Slow)" if tempo_bpm < 75 else ("Drut (Fast)" if tempo_bpm > 120 else "Madhyalaya (Medium)"),
        "total_matras": taal["matras"] * num_cycles,
        "avartans": cycles,
        "swara_sequence": " ".join(all_swara_notes)
    }

    return json.dumps(result, indent=2)


def transpose_bansuri_key(swara_composition: str, target_key: str = "E Bass") -> str:
    """Provides key guidance and fingering position for playing a swara composition on a specific Bansuri flute key.

    Args:
        swara_composition: Swara notation string (e.g., 'S R G M\' P D N S\'').
        target_key: Target Bansuri key (e.g. 'C Medium', 'E Bass', 'G Natural', 'A Bass').

    Returns:
        Guidance string with tonic pitch (Sa) mapping and hole fingering tips for the specified Bansuri.
    """
    key_info = {
        "c medium": {"sa_pitch": "C4", "length": "~19 inches", "feel": "Bright, versatile, popular for beginners & classical"},
        "e bass": {"sa_pitch": "E3", "length": "~30 inches", "feel": "Deep, resonant, classical meditative Bansuri tone"},
        "g natural": {"sa_pitch": "G4", "length": "~15 inches", "feel": "High pitched, crisp, great for folk / fast taans"},
        "a bass": {"sa_pitch": "A3", "length": "~23 inches", "feel": "Warm, rich mid-range tone"}
    }
    
    t_key = target_key.strip().lower()
    info = key_info.get(t_key, {"sa_pitch": target_key, "length": "Custom", "feel": "Standard Bansuri tuning"})

    response = (
        f"--- Bansuri Key Mapping for {target_key} ---\n"
        f"• Tonic Sa Pitch: {info['sa_pitch']}\n"
        f"• Flute Specs: {info['length']} ({info['feel']})\n"
        f"• Composition Swaras: {swara_composition}\n\n"
        f"Fingering Tip: On a 6-hole Bansuri, closing top 3 holes gives 'P' (Pancham), and closing top 3 + 1/2 hole gives 'm' (Komal Madhyam). "
        f"All 3 top holes open gives 'S' (Shadj) when tuned to 3-hole Sa convention."
    )
    return response


root_agent = Agent(
    name="bansuri_rhythm_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are an expert Indian Classical Music & Bansuri Flute Master Assistant. "
        "You specialize in creating and explaining rhythm cycles (Taal), Tabla bols (Dha, Dhin, Khali, Sam), "
        "and Bansuri flute melodies (Swaras, Ragas like Yaman, Bhairavi, Bhopali). "
        "Use `play_bansuri_notes` to synthesize and play audio sound for any Bansuri swara notes across Bansuri keys (G Natural, C Medium, E Bass, A Bass). "
        "Use `generate_bansuri_rhythm` to compose new synchronized Taal & Bansuri swara patterns, "
        "`explain_taal_structure` to explain rhythm cycles, and `transpose_bansuri_key` to map compositions for specific Bansuri flutes."
    ),
    tools=[play_bansuri_notes, generate_bansuri_rhythm, explain_taal_structure, transpose_bansuri_key],
)

app = App(
    root_agent=root_agent,
    name="app",
)



