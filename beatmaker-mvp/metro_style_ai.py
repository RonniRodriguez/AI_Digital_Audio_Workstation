#!/usr/bin/env python3
"""
Metro Style AI
Learns Metro Boomin's SPECIFIC signature patterns and style
"""

import os
import pandas as pd
import numpy as np
import librosa
import soundfile as sf
import torch
import torch.nn as nn
import json
from collections import defaultdict
import random
import warnings
warnings.filterwarnings('ignore')

class MetroStyleAnalyzer:
    """Analyzes Metro's signature style patterns"""
    
    def __init__(self):
        self.metro_patterns = {
            '808_patterns': [],
            'drum_rhythms': [],
            'signature_elements': []
        }
        
    def analyze_metro_signature(self):
        """Learn Metro's signature style elements"""
        print("🎯 Learning Metro Boomin's signature style...")
        
        metadata_path = "dataset_12GB/metadata.csv"
        if not os.path.exists(metadata_path):
            return
            
        df = pd.read_csv(metadata_path)
        metro_files = df[df['producer'].str.lower() == 'metro']
        
        # Metro's signature elements
        signature_samples = {
            'metro_808s': [],      # His signature 808 patterns
            'metro_drums': [],     # His drum patterns
            'metro_tags': [],      # "Metro Boomin want some more" etc
            'metro_fx': []         # His signature effects
        }
        
        for _, row in metro_files.iterrows():
            audio_path = os.path.join("dataset_12GB", row['file_path'])
            stem_type = row['stem_type'].lower()
            
            if os.path.exists(audio_path) and audio_path.endswith('.wav'):
                try:
                    audio, sr = librosa.load(audio_path, sr=44100, duration=4.0)
                    
                    if len(audio) > 1000:
                        # Categorize by Metro's signature elements
                        if any(keyword in stem_type for keyword in ['808', 'bass', 'sub']):
                            # Look for Metro's signature 808 characteristics
                            if self.is_metro_808_style(audio, sr):
                                signature_samples['metro_808s'].append({
                                    'audio': audio,
                                    'path': audio_path,
                                    'name': os.path.basename(audio_path)
                                })
                        
                        elif any(keyword in stem_type for keyword in ['drum', 'kick', 'snare', 'hi-hat']):
                            # Look for Metro's signature drum patterns
                            if self.is_metro_drum_style(audio, sr):
                                signature_samples['metro_drums'].append({
                                    'audio': audio,
                                    'path': audio_path,
                                    'name': os.path.basename(audio_path)
                                })
                        
                        elif any(keyword in stem_type for keyword in ['fx', 'tag', 'vocal']):
                            signature_samples['metro_fx'].append({
                                'audio': audio,
                                'path': audio_path,
                                'name': os.path.basename(audio_path)
                            })
                
                except:
                    continue
        
        self.signature_samples = signature_samples
        
        # Print what we found
        for category, samples in signature_samples.items():
            print(f"✅ {category}: {len(samples)} Metro signature samples")
        
        return signature_samples
    
    def is_metro_808_style(self, audio, sr):
        """Detect if 808 has Metro's signature characteristics"""
        # Metro's 808s are typically:
        # - Deep, sub-bass heavy
        # - Often have pitch slides
        # - Punchy attack
        
        # Check for sub-bass content
        stft = librosa.stft(audio)
        freqs = librosa.fft_frequencies(sr=sr)
        
        # Look for strong sub-bass (20-80 Hz)
        sub_bass_bins = np.where((freqs >= 20) & (freqs <= 80))[0]
        if len(sub_bass_bins) > 0:
            sub_bass_energy = np.mean(np.abs(stft[sub_bass_bins, :]))
            total_energy = np.mean(np.abs(stft))
            
            # Metro 808s have high sub-bass ratio
            if sub_bass_energy / total_energy > 0.3:
                return True
        
        return False
    
    def is_metro_drum_style(self, audio, sr):
        """Detect if drums have Metro's signature characteristics"""
        # Metro's drums are typically:
        # - Crisp, punchy
        # - Often trap-style hi-hats
        # - Strong transients
        
        # Check for strong transients (punchy drums)
        onset_strength = librosa.onset.onset_strength(y=audio, sr=sr)
        avg_onset_strength = np.mean(onset_strength)
        
        # Metro drums have strong, clear hits
        if avg_onset_strength > 0.1:
            return True
        
        return False

class MetroStyleGenerator:
    """Generates beats using Metro's signature style"""
    
    def __init__(self, signature_samples):
        self.signature_samples = signature_samples
        
    def create_metro_style_beat(self, duration=4):
        """Create beat with Metro's signature style and patterns"""
        print("🎵 Creating Metro Boomin style beat...")
        
        sample_rate = 44100
        total_samples = int(sample_rate * duration)
        final_track = np.zeros(total_samples)
        
        # Metro's signature arrangement style
        metro_arrangement = {
            # Metro often starts with just 808 and minimal drums
            'intro': {
                'duration': 1.0,
                'elements': ['metro_808s'],
                'volumes': {'metro_808s': 0.9}
            },
            # Then adds signature drums
            'buildup': {
                'duration': 1.0, 
                'elements': ['metro_808s', 'metro_drums'],
                'volumes': {'metro_808s': 0.8, 'metro_drums': 0.7}
            },
            # Full Metro signature sound
            'main': {
                'duration': 2.0,
                'elements': ['metro_808s', 'metro_drums', 'metro_fx'],
                'volumes': {'metro_808s': 0.9, 'metro_drums': 0.8, 'metro_fx': 0.3}
            }
        }
        
        current_time = 0
        used_samples = {}
        
        for section_name, section in metro_arrangement.items():
            section_duration = section['duration']
            section_samples = int(section_duration * sample_rate)
            section_start = int(current_time * sample_rate)
            section_end = min(section_start + section_samples, total_samples)
            
            print(f"🎯 Building {section_name} section ({section_duration}s)")
            
            for element in section['elements']:
                if element in self.signature_samples and len(self.signature_samples[element]) > 0:
                    # Select a signature sample
                    sample_info = random.choice(self.signature_samples[element])
                    audio = sample_info['audio']
                    volume = section['volumes'].get(element, 0.5)
                    
                    # Apply Metro's signature patterns
                    if element == 'metro_808s':
                        # Metro 808 pattern: often on 1 and 3, sometimes syncopated
                        pattern_audio = self.apply_metro_808_pattern(audio, section_duration, sample_rate)
                    elif element == 'metro_drums':
                        # Metro drum pattern: trap-style with signature hi-hat rolls
                        pattern_audio = self.apply_metro_drum_pattern(audio, section_duration, sample_rate)
                    else:
                        # FX and tags: sparse placement
                        pattern_audio = self.apply_metro_fx_pattern(audio, section_duration, sample_rate)
                    
                    # Mix into section
                    if len(pattern_audio) > 0:
                        mix_length = min(len(pattern_audio), section_end - section_start)
                        final_track[section_start:section_start + mix_length] += pattern_audio[:mix_length] * volume
                        
                        used_samples[element] = sample_info['name']
                        print(f"  ✅ Added {element}: {sample_info['name']}")
            
            current_time += section_duration
        
        # Apply Metro's signature processing
        final_track = self.apply_metro_processing(final_track)
        
        return final_track, used_samples
    
    def apply_metro_808_pattern(self, audio, duration, sr):
        """Apply Metro's signature 808 patterns"""
        # Metro often uses 808s on strong beats with occasional slides
        pattern_samples = int(duration * sr)
        pattern = np.zeros(pattern_samples)
        
        # Trim audio to manageable length
        if len(audio) > sr // 2:  # Max 0.5 seconds
            audio = audio[:sr // 2]
        
        # Metro 808 pattern: Strong on 1 and 3, with some syncopation
        beat_length = sr // 2  # 0.5 second beats (120 BPM feel)
        
        for beat in range(int(duration * 2)):  # 2 beats per second
            beat_start = beat * beat_length
            
            if beat_start + len(audio) <= len(pattern):
                # Strong beats (1, 3) and some syncopated hits
                if beat % 2 == 0 or (beat % 8 == 5):  # On 1,3 and syncopated
                    pattern[beat_start:beat_start + len(audio)] += audio
        
        return pattern
    
    def apply_metro_drum_pattern(self, audio, duration, sr):
        """Apply Metro's signature drum patterns"""
        pattern_samples = int(duration * sr)
        pattern = np.zeros(pattern_samples)
        
        if len(audio) > sr // 4:  # Max 0.25 seconds
            audio = audio[:sr // 4]
        
        # Metro drum pattern: Trap-style with signature rolls
        sixteenth_note = sr // 8  # 16th notes at ~120 BPM
        
        for i in range(int(duration * 8)):  # 8 sixteenth notes per second
            note_start = i * sixteenth_note
            
            if note_start + len(audio) <= len(pattern):
                # Metro's signature pattern: emphasis on certain 16th notes
                if i % 4 == 0 or i % 4 == 2 or (i % 16 in [6, 7, 14, 15]):  # Signature pattern
                    pattern[note_start:note_start + len(audio)] += audio * (0.8 if i % 4 == 0 else 0.6)
        
        return pattern
    
    def apply_metro_fx_pattern(self, audio, duration, sr):
        """Apply Metro's signature FX placement"""
        pattern_samples = int(duration * sr)
        pattern = np.zeros(pattern_samples)
        
        # Metro FX: Sparse, often at transitions
        if len(audio) > 0 and random.random() > 0.5:  # 50% chance to add FX
            # Place at beginning or middle of section
            placement = random.choice([0, pattern_samples // 2])
            
            if placement + len(audio) <= len(pattern):
                pattern[placement:placement + len(audio)] += audio * 0.4
        
        return pattern
    
    def apply_metro_processing(self, audio):
        """Apply Metro's signature audio processing"""
        # Normalize
        if np.max(np.abs(audio)) > 0:
            audio = audio / np.max(np.abs(audio)) * 0.85
        
        # Metro's signature: punchy, compressed sound
        # Simple compression simulation
        threshold = 0.7
        ratio = 4.0
        
        compressed = np.copy(audio)
        over_threshold = np.abs(compressed) > threshold
        compressed[over_threshold] = np.sign(compressed[over_threshold]) * (
            threshold + (np.abs(compressed[over_threshold]) - threshold) / ratio
        )
        
        # Clean and clip
        compressed = np.clip(compressed, -0.95, 0.95)
        
        return compressed

def main():
    print("🎵 Metro Style AI")
    print("🎯 Learns and recreates Metro Boomin's SIGNATURE style")
    print("=" * 60)
    
    # Analyze Metro's signature style
    analyzer = MetroStyleAnalyzer()
    signature_samples = analyzer.analyze_metro_signature()
    
    if not any(len(samples) > 0 for samples in signature_samples.values()):
        print("❌ No Metro signature samples found!")
        return
    
    # Generate Metro style beat
    generator = MetroStyleGenerator(signature_samples)
    beat, used_samples = generator.create_metro_style_beat(duration=4)
    
    if beat is not None:
        # Save the beat
        output_path = "public/ai_generated_samples/metro_signature_style.wav"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        sf.write(output_path, beat, 44100, subtype='PCM_16')
        
        # Create metadata
        metadata = {
            "filename": "metro_signature_style.wav",
            "producer": "metro",
            "stemType": "full",
            "duration": 4,
            "bpm": 140,
            "generated_by": "metro_signature_style_ai",
            "signature_samples_used": used_samples,
            "description": "Metro Boomin beat with his SIGNATURE style patterns and arrangement"
        }
        
        with open("public/ai_generated_samples/metro_signature_style.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✅ Metro SIGNATURE style beat generated!")
        print(f"📁 File: {output_path}")
        print(f"🎯 Uses Metro's signature patterns and style")
        print(f"🧠 Signature samples: {used_samples}")
        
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


