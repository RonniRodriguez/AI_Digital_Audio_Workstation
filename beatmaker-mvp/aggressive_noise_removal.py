#!/usr/bin/env python3
"""
Aggressive noise removal for the AI beats
"""

import os
import numpy as np
import librosa
import soundfile as sf
from scipy import signal
import json

def aggressive_noise_removal(audio, sr=22050):
    """Aggressively remove all noise and buzzing"""
    print("🔧 Aggressive noise removal...")
    
    # Remove DC offset
    audio = audio - np.mean(audio)
    
    # Very aggressive high-pass filter (remove everything below 200Hz)
    nyquist = sr / 2
    high_cutoff = 200 / nyquist
    b, a = signal.butter(6, high_cutoff, btype='high')
    audio = signal.filtfilt(b, a, audio)
    
    # Remove all AC hum frequencies and harmonics
    for freq in [50, 60, 100, 120, 150, 180, 200, 240, 300, 360, 400, 480]:
        if freq < nyquist:
            notch_freq = freq / nyquist
            b, a = signal.iirnotch(notch_freq, Q=50)
            audio = signal.filtfilt(b, a, audio)
    
    # Spectral subtraction to remove background noise
    # This is a more advanced technique
    stft = librosa.stft(audio)
    magnitude = np.abs(stft)
    phase = np.angle(stft)
    
    # Estimate noise floor (assume first 10% is mostly noise)
    noise_frames = int(0.1 * magnitude.shape[1])
    noise_floor = np.mean(magnitude[:, :noise_frames], axis=1, keepdims=True)
    
    # Apply spectral subtraction
    alpha = 2.0  # Over-subtraction factor
    beta = 0.01  # Floor factor
    enhanced_magnitude = magnitude - alpha * noise_floor
    enhanced_magnitude = np.maximum(enhanced_magnitude, beta * magnitude)
    
    # Reconstruct audio
    enhanced_stft = enhanced_magnitude * np.exp(1j * phase)
    audio = librosa.istft(enhanced_stft)
    
    # Final aggressive filtering
    # Band-pass filter to keep only musical frequencies (200Hz - 8kHz)
    low_cutoff = 200 / nyquist
    high_cutoff = 8000 / nyquist
    b, a = signal.butter(4, [low_cutoff, high_cutoff], btype='band')
    audio = signal.filtfilt(b, a, audio)
    
    # Soft limiting
    audio = np.tanh(audio * 0.5) * 0.8
    
    return audio

def create_ultra_clean_beat(producer="metro", duration=30):
    """Create ultra-clean beat with aggressive noise removal"""
    print(f"🎵 Creating ultra-clean beat for {producer}...")
    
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
                            # Aggressive cleaning
                            audio = aggressive_noise_removal(audio, sr)
                            # Take first 1.5 seconds max
                            audio = audio[:int(1.5 * sr)]
                            samples[keyword] = audio
                            print(f"  ✅ Loaded ultra-clean {keyword}: {file}")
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
    
    # Create ultra-clean beat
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
    
    # Apply pattern with very conservative mixing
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
                    
                    # Add sample to beat with very conservative mixing
                    end = min(step_offset + len(sample_audio), beat_length)
                    copy_length = end - step_offset
                    
                    if copy_length > 0:
                        # Very conservative volume levels
                        volume = {
                            'kick': 0.4,    # Much quieter
                            'snare': 0.3,   # Much quieter
                            'hihat': 0.1,   # Very quiet
                            '808': 0.5,     # Much quieter
                            'synth': 0.2,   # Much quieter
                            'fx': 0.1       # Very quiet
                        }.get(inst_name, 0.2)
                        
                        # Mix samples very carefully
                        beat[step_offset:end] += sample_audio[:copy_length] * volume
    
    # Final aggressive cleanup
    beat = aggressive_noise_removal(beat, sr)
    
    # Very conservative normalization
    max_val = np.max(np.abs(beat))
    if max_val > 0:
        beat = beat / max_val * 0.6  # Much more headroom
    
    return beat

def fix_all_beats_aggressive():
    """Fix all producer beats with aggressive noise removal"""
    producers = ["metro", "pierre", "kanye", "tm88", "wheezy"]
    
    for producer in producers:
        print(f"\n🔧 Aggressive fix for {producer.upper()}...")
        
        # Create ultra-clean beat
        beat = create_ultra_clean_beat(producer, duration=30)
        
        if beat is not None:
            # Save ultra-clean beat
            output_file = f"public/ai_generated_samples/{producer}_ultra_clean_beat.wav"
            sf.write(output_file, beat, 22050)
            print(f"✅ Saved ultra-clean beat: {output_file}")
            
            # Update JSON
            json_file = f"public/ai_generated_samples/{producer}_smart_ai.json"
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            data['audio_file'] = f"{producer}_ultra_clean_beat.wav"
            data['ultra_cleaned'] = True
            data['description'] = f"Ultra-clean AI-arranged {producer.upper()} beat using real samples"
            
            with open(json_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"✅ Updated JSON")
        else:
            print(f"❌ Failed to create beat for {producer}")

def main():
    print("🔧 Aggressive Noise Removal")
    print("=" * 60)
    print("📋 Ultra-aggressive noise and buzz removal")
    print()
    
    fix_all_beats_aggressive()
    
    print("\n" + "=" * 60)
    print("✅ Aggressive cleaning complete!")
    print("🎵 Beats should now be ultra-clean")

if __name__ == "__main__":
    main()


