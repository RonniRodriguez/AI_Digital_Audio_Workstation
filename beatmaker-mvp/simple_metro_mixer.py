#!/usr/bin/env python3
"""
Simple Metro Mixer
Just takes real Metro samples and mixes them cleanly (no complex processing)
"""

import os
import pandas as pd
import numpy as np
import librosa
import soundfile as sf
import json
import random
import warnings
warnings.filterwarnings('ignore')

def find_best_metro_samples():
    """Find the best Metro samples that actually work"""
    print("🔍 Finding working Metro samples...")
    
    metadata_path = "dataset_12GB/metadata.csv"
    if not os.path.exists(metadata_path):
        print("❌ No metadata found")
        return {}
    
    df = pd.read_csv(metadata_path)
    metro_files = df[df['producer'].str.lower() == 'metro']
    
    working_samples = {
        'drums': [],
        'bass': [],
        'other': []
    }
    
    for _, row in metro_files.iterrows():
        audio_path = os.path.join("dataset_12GB", row['file_path'])
        stem_type = row['stem_type'].lower()
        
        if os.path.exists(audio_path) and audio_path.endswith('.wav'):
            try:
                # Test load the sample
                audio, sr = librosa.load(audio_path, sr=44100, duration=2.0)
                
                # Check if it's actually good audio
                if len(audio) > 1000 and not np.all(audio == 0) and np.isfinite(audio).all():
                    # Categorize
                    if any(word in stem_type for word in ['drum', 'kick', 'snare', 'hi-hat', 'percussion']):
                        category = 'drums'
                    elif any(word in stem_type for word in ['bass', '808', 'sub']):
                        category = 'bass'
                    else:
                        category = 'other'
                    
                    working_samples[category].append({
                        'path': audio_path,
                        'audio': audio,
                        'name': os.path.basename(audio_path),
                        'stem_type': stem_type
                    })
                    
                    if len(working_samples[category]) <= 3:  # Show first few
                        print(f"✅ Found working {category}: {os.path.basename(audio_path)}")
            
            except Exception as e:
                continue
    
    for category, samples in working_samples.items():
        print(f"📊 {category}: {len(samples)} working samples")
    
    return working_samples

def create_simple_metro_beat(working_samples, duration=4):
    """Create a simple Metro beat by cleanly mixing samples"""
    print("🎵 Creating simple Metro beat...")
    
    sample_rate = 44100
    total_samples = int(sample_rate * duration)
    final_track = np.zeros(total_samples)
    
    used_samples = {}
    
    # Simple approach: layer a few good samples
    if len(working_samples['bass']) > 0:
        # Add bass/808
        bass_sample = random.choice(working_samples['bass'])
        bass_audio = bass_sample['audio']
        
        # Simple loop: repeat the bass sample
        bass_length = len(bass_audio)
        for start in range(0, total_samples, bass_length):
            end = min(start + bass_length, total_samples)
            final_track[start:end] += bass_audio[:end-start] * 0.7
        
        used_samples['bass'] = bass_sample['name']
        print(f"✅ Added bass: {bass_sample['name']}")
    
    if len(working_samples['drums']) > 0:
        # Add drums
        drum_sample = random.choice(working_samples['drums'])
        drum_audio = drum_sample['audio']
        
        # Simple drum pattern: every beat
        beat_interval = sample_rate  # 1 second intervals
        for beat in range(duration):
            start = beat * beat_interval
            end = min(start + len(drum_audio), total_samples)
            if end > start:
                final_track[start:end] += drum_audio[:end-start] * 0.6
        
        used_samples['drums'] = drum_sample['name']
        print(f"✅ Added drums: {drum_sample['name']}")
    
    if len(working_samples['other']) > 0:
        # Add some texture
        other_sample = random.choice(working_samples['other'])
        other_audio = other_sample['audio']
        
        # Add sparingly
        start = total_samples // 4  # Start 1/4 through
        end = min(start + len(other_audio), total_samples)
        if end > start:
            final_track[start:end] += other_audio[:end-start] * 0.4
        
        used_samples['other'] = other_sample['name']
        print(f"✅ Added texture: {other_sample['name']}")
    
    # Very simple normalization
    if np.max(np.abs(final_track)) > 0:
        final_track = final_track / np.max(np.abs(final_track)) * 0.8
    
    # Clean any issues
    final_track = np.nan_to_num(final_track, nan=0.0, posinf=0.0, neginf=0.0)
    final_track = np.clip(final_track, -0.9, 0.9)
    
    return final_track, used_samples

def main():
    print("🎵 Simple Metro Mixer")
    print("🔧 Clean mixing of real Metro samples (no complex processing)")
    print("=" * 60)
    
    # Find working samples
    working_samples = find_best_metro_samples()
    
    if not any(len(samples) > 0 for samples in working_samples.values()):
        print("❌ No working Metro samples found!")
        return
    
    # Create simple beat
    beat, used_samples = create_simple_metro_beat(working_samples, duration=4)
    
    if beat is not None and len(beat) > 0:
        # Save very simply
        output_path = "public/ai_generated_samples/metro_simple_mix.wav"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        try:
            # Use soundfile with explicit parameters
            sf.write(output_path, beat, 44100, subtype='PCM_16')
            print(f"💾 Saved to: {output_path}")
            
            # Test immediately
            test_audio, test_sr = sf.read(output_path)
            print(f"✅ Verified: {len(test_audio)} samples at {test_sr}Hz")
            
            # Create metadata
            metadata = {
                "filename": "metro_simple_mix.wav",
                "producer": "metro",
                "stemType": "full",
                "duration": 4,
                "generated_by": "simple_metro_mixer",
                "samples_used": used_samples,
                "description": "Simple clean mix of real Metro samples"
            }
            
            with open("public/ai_generated_samples/metro_simple_mix.json", "w") as f:
                json.dump(metadata, f, indent=2)
            
            print(f"✅ Simple Metro beat created!")
            print(f"🎵 Uses: {used_samples}")
            
        except Exception as e:
            print(f"❌ Error saving: {e}")
    
    else:
        print("❌ Failed to create beat")

if __name__ == "__main__":
    main()


