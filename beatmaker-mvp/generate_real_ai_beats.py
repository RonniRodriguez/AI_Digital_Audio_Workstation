#!/usr/bin/env python3
"""
Generate AI beats using ACTUAL real samples from our dataset
NO mathematical synthesis - only real samples arranged by AI
"""

import os
import numpy as np
import librosa
import soundfile as sf
import json
import shutil
from tqdm import tqdm

def load_real_samples(producer="metro"):
    """Load actual real samples from our dataset"""
    print(f"📂 Loading REAL samples for {producer}...")
    
    sample_dir = f"real_producer_dataset/{producer}"
    samples = {}
    
    if not os.path.exists(sample_dir):
        print(f"❌ No samples found for {producer}")
        return None
    
    # Load samples from each category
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
                            # Take first 2 seconds max
                            audio = audio[:int(2 * sr)]
                            samples[keyword] = audio
                            print(f"  ✅ Loaded {keyword}: {file}")
                            break
                        except Exception as e:
                            print(f"  ❌ Error loading {file}: {e}")
    
    return samples

def apply_ai_pattern(samples, pattern, bpm=140, duration=30):
    """Apply AI-learned pattern to real samples"""
    print(f"🎼 Applying AI pattern to real samples...")
    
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
    
    # Apply pattern
    for bar in range(duration * bpm // (60 * 4)):  # Number of bars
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
                        # Adjust volume based on instrument
                        volume = {
                            'kick': 0.8,
                            'snare': 0.7,
                            'hihat': 0.3,
                            '808': 0.9,
                            'synth': 0.5,
                            'fx': 0.4
                        }.get(inst_name, 0.5)
                        
                        beat[step_offset:end] += sample_audio[:copy_length] * volume
    
    # Normalize to prevent clipping
    max_val = np.max(np.abs(beat))
    if max_val > 0:
        beat = beat / max_val * 0.9
    
    return beat

def generate_real_ai_beat(producer="metro"):
    """Generate beat using real samples and AI pattern"""
    print(f"\n🎵 Generating REAL AI beat for {producer.upper()}...")
    
    # Load the AI pattern from JSON
    json_file = f"public/ai_generated_samples/{producer}_smart_ai.json"
    if not os.path.exists(json_file):
        print(f"❌ No AI pattern found for {producer}")
        return None
    
    with open(json_file, 'r') as f:
        ai_data = json.load(f)
    
    pattern = np.array(ai_data['pattern'])
    bpm = ai_data.get('bpm', 140)
    duration = ai_data.get('duration', 30)
    
    print(f"📊 Using AI pattern with {bpm} BPM for {duration}s")
    
    # Load real samples
    samples = load_real_samples(producer)
    if not samples:
        print(f"❌ No real samples found for {producer}")
        return None
    
    print(f"🎵 Found {len(samples)} real sample types: {list(samples.keys())}")
    
    # Apply AI pattern to real samples
    beat = apply_ai_pattern(samples, pattern, bpm, duration)
    
    # Save the beat
    output_file = f"public/ai_generated_samples/{producer}_real_ai_beat.wav"
    sf.write(output_file, beat, 22050)
    print(f"✅ Saved REAL AI beat: {output_file}")
    
    # Update JSON
    ai_data['audio_file'] = f"{producer}_real_ai_beat.wav"
    ai_data['real_samples_used'] = True
    ai_data['sample_types'] = list(samples.keys())
    ai_data['description'] = f"AI-arranged {producer.upper()} beat using REAL samples"
    
    with open(json_file, 'w') as f:
        json.dump(ai_data, f, indent=2)
    
    print(f"✅ Updated JSON with real sample info")
    
    return output_file

def main():
    print("🚀 REAL AI Beat Generator")
    print("=" * 60)
    print("📋 Using ACTUAL real samples + AI patterns")
    print("❌ NO mathematical synthesis")
    print()
    
    producers = ["metro", "pierre", "kanye", "tm88", "wheezy"]
    
    for producer in producers:
        try:
            generate_real_ai_beat(producer)
        except Exception as e:
            print(f"❌ Error generating {producer}: {e}")
    
    print("\n" + "=" * 60)
    print("✅ REAL AI beats generated!")
    print("🎵 These use ACTUAL samples from our dataset")
    print("🤖 Arranged by AI-learned patterns")

if __name__ == "__main__":
    main()


