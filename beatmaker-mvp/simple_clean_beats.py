#!/usr/bin/env python3
"""
Simple but effective noise removal for AI beats
"""

import os
import numpy as np
import librosa
import soundfile as sf
from scipy import signal
import json

def simple_clean_audio(audio, sr=22050):
    """Simple but effective noise removal"""
    print("🔧 Simple noise removal...")
    
    # Remove DC offset
    audio = audio - np.mean(audio)
    
    # High-pass filter to remove low-frequency noise
    nyquist = sr / 2
    high_cutoff = 100 / nyquist
    b, a = signal.butter(2, high_cutoff, btype='high')
    audio = signal.filtfilt(b, a, audio)
    
    # Remove 60Hz AC hum
    if 60 < nyquist:
        notch_freq = 60 / nyquist
        b, a = signal.iirnotch(notch_freq, Q=10)
        audio = signal.filtfilt(b, a, audio)
    
    # Remove 120Hz harmonic
    if 120 < nyquist:
        notch_freq = 120 / nyquist
        b, a = signal.iirnotch(notch_freq, Q=10)
        audio = signal.filtfilt(b, a, audio)
    
    # Soft limiting
    audio = np.tanh(audio * 0.7) * 0.8
    
    return audio

def create_simple_clean_beat(producer="metro", duration=30):
    """Create simple clean beat"""
    print(f"🎵 Creating simple clean beat for {producer}...")
    
    # Load real samples
    sample_dir = f"real_producer_dataset/{producer}"
    samples = {}
    
    if not os.path.exists(sample_dir):
        print(f"❌ No samples found for {producer}")
        return None
    
    # Load and clean samples
    categories = {
        'drums': ['kick', 'snare', 'hihat'],
        '808s': ['808', 'bass'],
        'synths': ['synth'],
        'keys': ['key', 'piano'],
        'fx': ['fx', 'effect']
    }
    
    for category, keywords in categories.items():
        cat_dir = os.path.join(sample_dir, category)
        if os.path.exists(cat_dir):
            files = [f for f in os.listdir(cat_dir) if f.endswith('.wav')]
            
            for keyword in keywords:
                for file in files:
                    if keyword in file.lower():
                        try:
                            audio, sr = librosa.load(os.path.join(cat_dir, file), sr=22050)
                            # Simple cleaning
                            audio = simple_clean_audio(audio, sr)
                            # Take first 1 second max
                            audio = audio[:int(1 * sr)]
                            samples[keyword] = audio
                            print(f"  ✅ Loaded clean {keyword}: {file}")
                            break
                        except Exception as e:
                            print(f"  ❌ Error loading {file}: {e}")
    
    if not samples:
        print(f"❌ No samples loaded for {producer}")
        return None
    
    # Load AI pattern
    json_file = f"public/ai_generated_samples/{producer}_smart_ai.json"
    if not os.path.exists(json_file):
        print(f"❌ No AI pattern found for {producer}")
        return None
    
    with open(json_file, 'r') as f:
        ai_data = json.load(f)
    
    pattern = np.array(ai_data['pattern'])
    bpm = ai_data.get('bpm', 140)
    
    # Create simple clean beat
    sr = 22050
    beat_length = int(sr * duration)
    beat = np.zeros(beat_length)
    
    # Calculate timing
    samples_per_beat = int(60 * sr / bpm)
    samples_per_16th = samples_per_beat // 4
    
    # Pattern: [kick, snare, hihat, 808, synth, fx]
    instrument_map = {
        0: 'kick',
        1: 'snare', 
        2: 'hihat',
        3: '808',
        4: 'synth',
        5: 'fx'
    }
    
    # Apply pattern with simple mixing
    for bar in range(duration * bpm // (60 * 4)):
        bar_offset = bar * 16 * samples_per_16th
        
        for step in range(16):
            step_offset = bar_offset + step * samples_per_16th
            if step_offset >= beat_length:
                break
            
            # Check each instrument
            for inst_idx, inst_name in instrument_map.items():
                if inst_name in samples and pattern[inst_idx][step] > 0.5:
                    sample_audio = samples[inst_name]
                    
                    # Add sample to beat
                    end = min(step_offset + len(sample_audio), beat_length)
                    copy_length = end - step_offset
                    
                    if copy_length > 0:
                        # Simple volume levels
                        volume = {
                            'kick': 0.5,
                            'snare': 0.4,
                            'hihat': 0.15,
                            '808': 0.6,
                            'synth': 0.25,
                            'fx': 0.15
                        }.get(inst_name, 0.3)
                        
                        beat[step_offset:end] += sample_audio[:copy_length] * volume
    
    # Final simple cleanup
    beat = simple_clean_audio(beat, sr)
    
    # Simple normalization
    max_val = np.max(np.abs(beat))
    if max_val > 0:
        beat = beat / max_val * 0.7
    
    return beat

def fix_all_beats_simple():
    """Fix all producer beats with simple cleaning"""
    producers = ["metro", "pierre", "kanye", "tm88", "wheezy"]
    
    for producer in producers:
        print(f"\n🔧 Simple fix for {producer.upper()}...")
        
        # Create simple clean beat
        beat = create_simple_clean_beat(producer, duration=30)
        
        if beat is not None:
            # Save simple clean beat
            output_file = f"public/ai_generated_samples/{producer}_simple_clean_beat.wav"
            sf.write(output_file, beat, 22050)
            print(f"✅ Saved simple clean beat: {output_file}")
            
            # Update JSON
            json_file = f"public/ai_generated_samples/{producer}_smart_ai.json"
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            data['audio_file'] = f"{producer}_simple_clean_beat.wav"
            data['simple_cleaned'] = True
            data['description'] = f"Simple clean AI-arranged {producer.upper()} beat using real samples"
            
            with open(json_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"✅ Updated JSON")
        else:
            print(f"❌ Failed to create beat for {producer}")

def main():
    print("🔧 Simple Noise Removal")
    print("=" * 60)
    print("📋 Simple but effective noise removal")
    print()
    
    fix_all_beats_simple()
    
    print("\n" + "=" * 60)
    print("✅ Simple cleaning complete!")
    print("🎵 Beats should now be clean without buzzing")

if __name__ == "__main__":
    main()


