#!/usr/bin/env python3
"""
AI + Mathematical Metro Generator
Uses AI to learn Metro patterns, then generates audio using mathematical synthesis (like the good version)
"""

import os
import pandas as pd
import numpy as np
import soundfile as sf
import json
from sklearn.cluster import KMeans
import random
import warnings
warnings.filterwarnings('ignore')

class MetroPatternAI:
    """AI that learns Metro's patterns from the dataset"""
    
    def __init__(self):
        self.metro_patterns = {
            'tempo_preferences': [],
            'key_preferences': [],
            'arrangement_patterns': [],
            'instrument_combinations': []
        }
    
    def analyze_metro_dataset(self):
        """Analyze the Metro dataset to learn his patterns"""
        print("🧠 AI analyzing Metro's patterns from dataset...")
        
        metadata_path = "dataset_12GB/metadata.csv"
        if not os.path.exists(metadata_path):
            print("❌ No metadata found")
            return
        
        df = pd.read_csv(metadata_path)
        metro_files = df[df['producer'].str.lower() == 'metro']
        
        print(f"📊 Analyzing {len(metro_files)} Metro samples...")
        
        # Learn Metro's preferences
        tempos = []
        keys = []
        stem_combinations = []
        
        for _, row in metro_files.iterrows():
            # Extract patterns from metadata
            if 'bpm' in row and pd.notna(row['bpm']):
                tempos.append(row['bpm'])
            
            if 'key' in row and pd.notna(row['key']):
                keys.append(str(row['key']))
            
            stem_combinations.append(row['stem_type'])
        
        # AI learns Metro's preferences
        if tempos and len([t for t in tempos if t > 0]) > 0:
            valid_tempos = [t for t in tempos if t > 0]
            self.metro_patterns['preferred_tempo'] = int(np.median(valid_tempos))
        else:
            self.metro_patterns['preferred_tempo'] = 140  # Default Metro tempo
        
        if keys:
            # Find most common key
            key_counts = {}
            for key in keys:
                key_counts[key] = key_counts.get(key, 0) + 1
            self.metro_patterns['preferred_key'] = max(key_counts, key=key_counts.get)
        else:
            self.metro_patterns['preferred_key'] = 'A minor'  # Metro's common key
        
        # Learn instrument combinations
        stem_counts = {}
        for stem in stem_combinations:
            stem_counts[stem] = stem_counts.get(stem, 0) + 1
        
        # AI identifies Metro's most used elements
        top_stems = sorted(stem_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        self.metro_patterns['top_instruments'] = [stem[0] for stem in top_stems]
        
        print(f"🎯 AI learned Metro's patterns:")
        print(f"  Preferred tempo: {self.metro_patterns['preferred_tempo']} BPM")
        print(f"  Preferred key: {self.metro_patterns['preferred_key']}")
        print(f"  Top instruments: {self.metro_patterns['top_instruments']}")
        
        return self.metro_patterns

class MathematicalMetroSynthesizer:
    """Mathematical synthesis that sounds good (like the previous version)"""
    
    def __init__(self, ai_patterns):
        self.ai_patterns = ai_patterns
        self.sample_rate = 44100
    
    def generate_metro_808(self, duration=0.5, frequency=55):
        """Generate Metro-style 808 using mathematical synthesis"""
        samples = int(duration * self.sample_rate)
        t = np.linspace(0, duration, samples)
        
        # Metro 808 characteristics (mathematical)
        # Deep sine wave with pitch bend and harmonics
        base_freq = frequency
        
        # Pitch bend (Metro signature)
        pitch_bend = np.exp(-t * 8) * 0.3  # Quick pitch drop
        freq_modulated = base_freq * (1 + pitch_bend)
        
        # Generate 808
        wave = np.sin(2 * np.pi * freq_modulated * t)
        
        # Add sub harmonics for that Metro depth
        wave += 0.3 * np.sin(2 * np.pi * freq_modulated * 0.5 * t)  # Sub octave
        wave += 0.2 * np.sin(2 * np.pi * freq_modulated * 2 * t)    # Harmonic
        
        # Metro-style envelope (punchy attack, sustained body)
        attack = np.exp(-t * 15)  # Quick attack
        sustain = np.exp(-t * 2)  # Sustained body
        envelope = attack * 0.3 + sustain * 0.7
        
        wave *= envelope
        
        # Normalize
        if np.max(np.abs(wave)) > 0:
            wave = wave / np.max(np.abs(wave)) * 0.8
        
        return wave
    
    def generate_metro_drums(self, duration=0.1):
        """Generate Metro-style drums using mathematical synthesis"""
        samples = int(duration * self.sample_rate)
        t = np.linspace(0, duration, samples)
        
        # Metro drums: punchy, crisp
        # Kick drum component
        kick_freq = 60
        kick = np.sin(2 * np.pi * kick_freq * t)
        kick *= np.exp(-t * 30)  # Sharp decay
        
        # Snare component (noise + tone)
        snare_tone = np.sin(2 * np.pi * 200 * t) * 0.3
        snare_noise = np.random.normal(0, 0.1, samples) * 0.7
        snare = (snare_tone + snare_noise) * np.exp(-t * 25)
        
        # Combine
        drum = kick * 0.7 + snare * 0.6
        
        # Normalize
        if np.max(np.abs(drum)) > 0:
            drum = drum / np.max(np.abs(drum)) * 0.9
        
        return drum
    
    def generate_metro_synth(self, duration=1.0, frequency=220):
        """Generate Metro-style synth using mathematical synthesis"""
        samples = int(duration * self.sample_rate)
        t = np.linspace(0, duration, samples)
        
        # Metro synth: warm, atmospheric
        base_freq = frequency
        
        # Multiple oscillators for richness
        osc1 = np.sin(2 * np.pi * base_freq * t)
        osc2 = np.sin(2 * np.pi * base_freq * 1.01 * t) * 0.7  # Slight detune
        osc3 = np.sin(2 * np.pi * base_freq * 2 * t) * 0.3     # Octave up
        
        synth = osc1 + osc2 + osc3
        
        # Metro-style filter sweep
        cutoff_sweep = np.exp(-t * 2) * 0.5 + 0.5
        
        # Simple low-pass filter simulation
        filtered = np.zeros_like(synth)
        for i in range(1, len(synth)):
            filtered[i] = filtered[i-1] * (1 - cutoff_sweep[i]) + synth[i] * cutoff_sweep[i]
        
        # Envelope
        envelope = np.exp(-t * 0.5)  # Slow decay
        filtered *= envelope
        
        # Normalize
        if np.max(np.abs(filtered)) > 0:
            filtered = filtered / np.max(np.abs(filtered)) * 0.6
        
        return filtered

class AIMetroGenerator:
    """Combines AI pattern learning with mathematical synthesis"""
    
    def __init__(self, ai_patterns):
        self.ai_patterns = ai_patterns
        self.synthesizer = MathematicalMetroSynthesizer(ai_patterns)
        self.sample_rate = 44100
    
    def generate_ai_metro_beat(self, duration=4):
        """Generate Metro beat using AI patterns + mathematical synthesis"""
        print("🤖 Generating Metro beat using AI patterns + mathematical synthesis...")
        
        total_samples = int(duration * self.sample_rate)
        final_track = np.zeros(total_samples)
        
        # Use AI-learned tempo
        bpm = self.ai_patterns['preferred_tempo']
        beat_interval = 60.0 / bpm  # Seconds per beat
        beat_samples = int(beat_interval * self.sample_rate)
        
        print(f"🎯 Using AI-learned tempo: {bpm} BPM")
        
        # Generate elements using mathematical synthesis
        metro_808 = self.synthesizer.generate_metro_808(duration=beat_interval * 2)
        metro_drum = self.synthesizer.generate_metro_drums(duration=0.1)
        metro_synth = self.synthesizer.generate_metro_synth(duration=beat_interval * 4)
        
        # AI-determined arrangement pattern
        arrangement = {
            'intro': {'duration': 1.0, 'elements': ['808']},
            'buildup': {'duration': 1.0, 'elements': ['808', 'drums']},
            'main': {'duration': 2.0, 'elements': ['808', 'drums', 'synth']}
        }
        
        current_time = 0
        
        for section_name, section in arrangement.items():
            section_duration = section['duration']
            section_start = int(current_time * self.sample_rate)
            section_end = int((current_time + section_duration) * self.sample_rate)
            
            print(f"🎵 Building {section_name} section...")
            
            # Add 808s
            if '808' in section['elements']:
                for beat in range(int(section_duration / beat_interval)):
                    beat_start = section_start + beat * beat_samples
                    beat_end = min(beat_start + len(metro_808), section_end, total_samples)
                    if beat_end > beat_start:
                        final_track[beat_start:beat_end] += metro_808[:beat_end - beat_start] * 0.8
            
            # Add drums
            if 'drums' in section['elements']:
                for beat in range(int(section_duration * 4)):  # 4 hits per second
                    drum_start = section_start + beat * (beat_samples // 4)
                    drum_end = min(drum_start + len(metro_drum), section_end, total_samples)
                    if drum_end > drum_start and beat % 2 == 0:  # Every other hit
                        final_track[drum_start:drum_end] += metro_drum[:drum_end - drum_start] * 0.7
            
            # Add synth
            if 'synth' in section['elements']:
                synth_start = section_start
                synth_end = min(synth_start + len(metro_synth), section_end, total_samples)
                if synth_end > synth_start:
                    final_track[synth_start:synth_end] += metro_synth[:synth_end - synth_start] * 0.5
            
            current_time += section_duration
        
        # Final processing
        if np.max(np.abs(final_track)) > 0:
            final_track = final_track / np.max(np.abs(final_track)) * 0.85
        
        final_track = np.clip(final_track, -0.9, 0.9)
        
        return final_track

def main():
    print("🎵 AI + Mathematical Metro Generator")
    print("🧠 AI learns patterns + Mathematical synthesis creates audio")
    print("=" * 70)
    
    # AI learns Metro's patterns
    pattern_ai = MetroPatternAI()
    ai_patterns = pattern_ai.analyze_metro_dataset()
    
    if not ai_patterns:
        print("❌ Failed to learn Metro patterns")
        return
    
    # Generate beat using AI patterns + mathematical synthesis
    generator = AIMetroGenerator(ai_patterns)
    beat = generator.generate_ai_metro_beat(duration=4)
    
    if beat is not None:
        # Save the beat
        output_path = "public/ai_generated_samples/metro_ai_mathematical.wav"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        sf.write(output_path, beat, 44100, subtype='PCM_16')
        
        # Create metadata
        metadata = {
            "filename": "metro_ai_mathematical.wav",
            "producer": "metro",
            "stemType": "full",
            "duration": 4,
            "bpm": ai_patterns['preferred_tempo'],
            "key": ai_patterns['preferred_key'],
            "generated_by": "ai_mathematical_metro_generator",
            "ai_learned_patterns": ai_patterns,
            "description": "Metro beat using AI-learned patterns with mathematical synthesis (best of both worlds)"
        }
        
        with open("public/ai_generated_samples/metro_ai_mathematical.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✅ AI + Mathematical Metro beat generated!")
        print(f"📁 File: {output_path}")
        print(f"🧠 AI learned Metro's patterns, math created the audio")
        
        # Test file
        try:
            test_audio, test_sr = sf.read(output_path)
            print(f"✅ File verified: {len(test_audio)} samples at {test_sr}Hz")
        except Exception as e:
            print(f"❌ Error verifying file: {e}")
    
    else:
        print("❌ Failed to generate beat")

if __name__ == "__main__":
    main()
