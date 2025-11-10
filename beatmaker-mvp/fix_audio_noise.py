#!/usr/bin/env python3
"""
Fix audio noise and AC hum in the AI-generated beats
"""

import os
import numpy as np
import librosa
import soundfile as sf
from scipy import signal
import json

def remove_noise_and_hum(audio, sr=22050):
    """Remove AC hum and noise from audio"""
    print("🔧 Cleaning audio noise...")
    
    # Remove DC offset
    audio = audio - np.mean(audio)
    
    # High-pass filter to remove low-frequency hum (below 80Hz)
    nyquist = sr / 2
    high_cutoff = 80 / nyquist
    b, a = signal.butter(4, high_cutoff, btype='high')
    audio = signal.filtfilt(b, a, audio)
    
    # Remove 60Hz AC hum and harmonics (120Hz, 180Hz, 240Hz)
    for freq in [60, 120, 180, 240]:
        if freq < nyquist:
            # Create notch filter for each harmonic
            notch_freq = freq / nyquist
            b, a = signal.iirnotch(notch_freq, Q=30)
            audio = signal.filtfilt(b, a, audio)
    
    # Soft limiting to prevent harsh clipping
    audio = np.tanh(audio * 0.8) * 0.9
    
    # Gentle noise gate (remove very quiet parts)
    threshold = 0.01
    audio[np.abs(audio) < threshold] *= 0.1
    
    return audio

def create_clean_beat(producer="metro", duration=30):
    """Create a clean beat without noise"""
    print(f"🎵 Creating clean beat for {producer}...")
    
    # Load real samples
    sample_dir = f"real_producer_dataset/{producer}"
    samples = {}
    
    if not os.path.exists(sample_dir):
        print(f"❌ No samples found for {producer}")
        return None
    
    # Load samples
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
                            # Clean the sample
                            audio = remove_noise_and_hum(audio, sr)
                            # Take first 2 seconds max
                            audio = audio[:int(2 * sr)]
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
    
    # Create clean beat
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
    
    # Apply pattern with proper mixing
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
                    
                    # Add sample to beat with proper mixing
                    end = min(step_offset + len(sample_audio), beat_length)
                    copy_length = end - step_offset
                    
                    if copy_length > 0:
                        # Adjust volume based on instrument
                        volume = {
                            'kick': 0.6,    # Reduced to prevent overpowering
                            'snare': 0.5,   # Reduced
                            'hihat': 0.2,   # Much quieter
                            '808': 0.7,     # Reduced
                            'synth': 0.3,   # Reduced
                            'fx': 0.2       # Much quieter
                        }.get(inst_name, 0.3)
                        
                        # Mix samples properly (don't just add)
                        beat[step_offset:end] += sample_audio[:copy_length] * volume
    
    # Final cleanup
    beat = remove_noise_and_hum(beat, sr)
    
    # Normalize carefully
    max_val = np.max(np.abs(beat))
    if max_val > 0:
        beat = beat / max_val * 0.8  # Leave more headroom
    
    return beat

def fix_all_beats():
    """Fix all producer beats"""
    producers = ["metro", "pierre", "kanye", "tm88", "wheezy"]
    
    for producer in producers:
        print(f"\n🔧 Fixing {producer.upper()} beat...")
        
        # Create clean beat
        beat = create_clean_beat(producer, duration=30)
        
        if beat is not None:
            # Save clean beat
            output_file = f"public/ai_generated_samples/{producer}_clean_ai_beat.wav"
            sf.write(output_file, beat, 22050)
            print(f"✅ Saved clean beat: {output_file}")
            
            # Update JSON
            json_file = f"public/ai_generated_samples/{producer}_smart_ai.json"
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            data['audio_file'] = f"{producer}_clean_ai_beat.wav"
            data['cleaned'] = True
            data['description'] = f"Clean AI-arranged {producer.upper()} beat using real samples"
            
            with open(json_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"✅ Updated JSON")
        else:
            print(f"❌ Failed to create beat for {producer}")

def main():
    print("🔧 Audio Noise Cleaner")
    print("=" * 60)
    print("📋 Removing AC hum and noise from AI beats")
    print()
    
    fix_all_beats()
    
    print("\n" + "=" * 60)
    print("✅ Audio cleaning complete!")
    print("🎵 Beats should now be clean without AC hum")

if __name__ == "__main__":
    main()


