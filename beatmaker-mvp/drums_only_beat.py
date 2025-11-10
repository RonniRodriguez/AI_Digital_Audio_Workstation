#!/usr/bin/env python3
"""
Create beats using ONLY the drum samples (no NSynth)
To eliminate buzzing from potentially corrupted NSynth samples
"""

import os
import numpy as np
import librosa
import soundfile as sf
import json

def create_drums_only_beat(producer="metro", duration=30):
    """Create beat using only drum samples"""
    print(f"🥁 Creating drums-only beat for {producer}...")
    
    # Load ONLY drum samples
    sample_dir = f"real_producer_dataset/{producer}/drums"
    samples = {}
    
    if not os.path.exists(sample_dir):
        print(f"❌ No drum samples found for {producer}")
        return None
    
    # Load drum samples only
    files = [f for f in os.listdir(sample_dir) if f.endswith('.wav')]
    
    for file in files:
        try:
            audio, sr = librosa.load(os.path.join(sample_dir, file), sr=44100)
            
            # Identify sample type
            if 'kick' in file.lower():
                samples['kick'] = audio[:int(0.5 * sr)]
                print(f"  ✅ Loaded kick: {file}")
            elif 'snare' in file.lower():
                samples['snare'] = audio[:int(0.3 * sr)]
                print(f"  ✅ Loaded snare: {file}")
            elif 'hihat' in file.lower() or 'hat' in file.lower():
                if 'closed' in file.lower():
                    samples['hihat'] = audio[:int(0.1 * sr)]
                    print(f"  ✅ Loaded closed hihat: {file}")
                elif 'open' in file.lower():
                    samples['hihat_open'] = audio[:int(0.3 * sr)]
                    print(f"  ✅ Loaded open hihat: {file}")
            elif '808' in file.lower():
                samples['808'] = audio[:int(1.0 * sr)]
                print(f"  ✅ Loaded 808: {file}")
        except Exception as e:
            print(f"  ❌ Error loading {file}: {e}")
    
    if not samples:
        print(f"❌ No drum samples loaded for {producer}")
        return None
    
    # Create simple drum pattern
    sr = 44100
    beat_length = int(sr * duration)
    beat = np.zeros(beat_length)
    
    # BPM
    bpm = 140 if producer == "metro" else 160
    samples_per_beat = int(60 * sr / bpm)
    samples_per_16th = samples_per_beat // 4
    
    # Simple drum pattern
    for bar in range(duration * bpm // (60 * 4)):
        bar_offset = bar * 16 * samples_per_16th
        
        for step in range(16):
            step_offset = bar_offset + step * samples_per_16th
            if step_offset >= beat_length:
                break
            
            # Kick on 1, 5, 9, 13
            if step % 4 == 0 and 'kick' in samples:
                sample = samples['kick']
                end = min(step_offset + len(sample), beat_length)
                beat[step_offset:end] += sample[:end-step_offset] * 0.6
            
            # Snare on 5, 13
            if (step == 4 or step == 12) and 'snare' in samples:
                sample = samples['snare']
                end = min(step_offset + len(sample), beat_length)
                beat[step_offset:end] += sample[:end-step_offset] * 0.5
            
            # Hi-hat on all
            if 'hihat' in samples:
                sample = samples['hihat']
                end = min(step_offset + len(sample), beat_length)
                beat[step_offset:end] += sample[:end-step_offset] * 0.2
            
            # 808 on 1 and 9
            if (step == 0 or step == 8) and '808' in samples:
                sample = samples['808']
                end = min(step_offset + len(sample), beat_length)
                beat[step_offset:end] += sample[:end-step_offset] * 0.5
    
    # Normalize
    max_val = np.max(np.abs(beat))
    if max_val > 0:
        beat = beat / max_val * 0.7
    
    return beat

def test_nsynth_sample():
    """Test if NSynth samples are causing the buzzing"""
    print("\n🔍 Testing NSynth samples for buzzing...")
    
    # Test a few NSynth samples
    test_files = [
        "real_dataset_complete/producers/metro/synths/metro_synths_0001.wav",
        "real_dataset_complete/producers/metro/keys/metro_keys_0001.wav",
        "real_dataset_complete/producers/metro/fx/metro_fx_0001.wav"
    ]
    
    for file in test_files:
        if os.path.exists(file):
            try:
                audio, sr = librosa.load(file, sr=44100)
                
                # Check for issues
                dc_offset = np.mean(audio)
                max_val = np.max(np.abs(audio))
                
                print(f"\n📊 {os.path.basename(file)}:")
                print(f"   DC offset: {dc_offset:.4f}")
                print(f"   Max value: {max_val:.4f}")
                
                # Check for constant tone (buzzing)
                fft = np.fft.fft(audio[:44100])  # First second
                freqs = np.fft.fftfreq(len(fft), 1/sr)
                
                # Find dominant frequencies
                magnitude = np.abs(fft)
                peaks = np.argsort(magnitude)[-5:]  # Top 5 frequencies
                
                print(f"   Dominant frequencies:")
                for peak in peaks:
                    if freqs[peak] > 0 and freqs[peak] < 1000:
                        print(f"     {freqs[peak]:.1f} Hz (magnitude: {magnitude[peak]:.0f})")
                
            except Exception as e:
                print(f"❌ Error testing {file}: {e}")

def main():
    print("🥁 Drums-Only Beat Generator")
    print("=" * 60)
    print("📋 Creating beats with ONLY drum samples (no NSynth)")
    print()
    
    # Test NSynth samples first
    test_nsynth_sample()
    
    print("\n" + "=" * 60)
    print("🥁 Creating drums-only beats...")
    
    producers = ["metro", "pierre", "kanye", "tm88", "wheezy"]
    
    for producer in producers:
        print(f"\n🔧 Creating drums-only beat for {producer.upper()}...")
        
        # Create drums-only beat
        beat = create_drums_only_beat(producer, duration=30)
        
        if beat is not None:
            # Save drums-only beat
            output_file = f"public/ai_generated_samples/{producer}_drums_only.wav"
            sf.write(output_file, beat, 44100)
            print(f"✅ Saved drums-only beat: {output_file}")
            
            # Update JSON
            json_file = f"public/ai_generated_samples/{producer}_smart_ai.json"
            if os.path.exists(json_file):
                with open(json_file, 'r') as f:
                    data = json.load(f)
                
                data['audio_file'] = f"{producer}_drums_only.wav"
                data['drums_only'] = True
                data['description'] = f"Drums-only {producer.upper()} beat (no buzzing)"
                
                with open(json_file, 'w') as f:
                    json.dump(data, f, indent=2)
                
                print(f"✅ Updated JSON")
        else:
            print(f"❌ Failed to create beat for {producer}")
    
    print("\n" + "=" * 60)
    print("✅ Drums-only beats created!")
    print("🎵 These should have NO buzzing (only drum samples)")

if __name__ == "__main__":
    main()


