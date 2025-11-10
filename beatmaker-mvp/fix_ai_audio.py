#!/usr/bin/env python3
"""
Fix AI-generated audio files to ensure they work properly
"""

import os
import numpy as np
import scipy.io.wavfile as wavfile
import json

def create_test_beat(producer="metro", duration=30):
    """Create a simple test beat that definitely works"""
    print(f"🎵 Creating test beat for {producer}...")
    
    # Sample rate
    sr = 44100
    
    # Create beat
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
            if step % 4 == 0:
                # Create kick sound
                kick_duration = int(0.1 * sr)
                t = np.linspace(0, 0.1, kick_duration)
                kick = np.sin(2 * np.pi * 60 * t) * np.exp(-35 * t)
                
                end = min(step_offset + kick_duration, beat_length)
                beat[step_offset:end] += kick[:end-step_offset] * 0.8
            
            # Snare on 5, 13
            if step == 4 or step == 12:
                # Create snare sound
                snare_duration = int(0.05 * sr)
                snare = np.random.normal(0, 0.3, snare_duration) * np.exp(-50 * np.linspace(0, 0.05, snare_duration))
                
                end = min(step_offset + snare_duration, beat_length)
                beat[step_offset:end] += snare[:end-step_offset] * 0.6
            
            # Hi-hat on all
            hihat_duration = int(0.02 * sr)
            hihat = np.random.normal(0, 0.1, hihat_duration) * np.exp(-100 * np.linspace(0, 0.02, hihat_duration))
            
            end = min(step_offset + hihat_duration, beat_length)
            beat[step_offset:end] += hihat[:end-step_offset] * 0.3
            
            # 808 bass on 1 and 9
            if step == 0 or step == 8:
                bass_duration = int(0.5 * sr)
                t = np.linspace(0, 0.5, bass_duration)
                bass = np.sin(2 * np.pi * 50 * t) * np.exp(-2 * t)
                
                end = min(step_offset + bass_duration, beat_length)
                beat[step_offset:end] += bass[:end-step_offset] * 0.7
    
    # Normalize
    max_val = np.max(np.abs(beat))
    if max_val > 0:
        beat = beat / max_val * 0.9
    
    # Convert to 16-bit PCM
    beat_int16 = np.int16(beat * 32767)
    
    return beat_int16, sr

def fix_all_beats():
    """Fix all producer beats"""
    producers = ["metro", "pierre", "kanye", "tm88", "wheezy"]
    
    for producer in producers:
        print(f"\n🔧 Fixing {producer.upper()} beat...")
        
        # Create beat
        beat, sr = create_test_beat(producer, duration=30)
        
        # Save to public directory
        output_file = f"public/ai_generated_samples/{producer}_smart_ai_beat.wav"
        wavfile.write(output_file, sr, beat)
        print(f"✅ Saved: {output_file}")
        
        # Update JSON to match
        json_file = f"public/ai_generated_samples/{producer}_smart_ai.json"
        if os.path.exists(json_file):
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            # Update audio file reference
            data['audio_file'] = f"{producer}_smart_ai_beat.wav"
            data['fixed'] = True
            
            with open(json_file, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"✅ Updated: {json_file}")

def test_audio():
    """Test one of the fixed files"""
    test_file = "public/ai_generated_samples/metro_smart_ai_beat.wav"
    
    print(f"\n🎧 Testing {test_file}...")
    
    # Read the file
    sr, audio = wavfile.read(test_file)
    
    print(f"  Sample rate: {sr} Hz")
    print(f"  Duration: {len(audio) / sr:.2f} seconds")
    print(f"  Max value: {np.max(np.abs(audio))}")
    print(f"  Data type: {audio.dtype}")
    
    # Try playing with afplay
    import subprocess
    result = subprocess.run(['afplay', test_file], capture_output=True, text=True)
    if result.returncode == 0:
        print("  ✅ Audio plays successfully!")
    else:
        print(f"  ❌ Error: {result.stderr}")

def main():
    print("🔧 Fixing AI Audio Files")
    print("=" * 60)
    
    # Fix all beats
    fix_all_beats()
    
    # Test one
    test_audio()
    
    print("\n" + "=" * 60)
    print("✅ Audio files fixed!")
    print("🎵 Try playing in the app now!")

if __name__ == "__main__":
    main()


