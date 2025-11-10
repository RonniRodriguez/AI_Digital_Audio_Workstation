#!/usr/bin/env python3
"""
Real Sample AI Generator
Uses the actual collected audio samples from our 12GB dataset
"""

import os
import pandas as pd
import numpy as np
import librosa
import random
import json
from scipy.io import wavfile

def load_real_metro_samples():
    """Load actual Metro Boomin samples from our collected dataset"""
    
    # Check if metadata exists
    metadata_path = "dataset_12GB/metadata.csv"
    if not os.path.exists(metadata_path):
        print(f"❌ Dataset not found: {metadata_path}")
        return None
    
    # Load metadata
    df = pd.read_csv(metadata_path)
    
    # Filter for Metro Boomin samples only
    metro_samples = df[df['producer'].str.lower() == 'metro'].copy()
    
    print(f"📊 Found {len(metro_samples)} Metro Boomin samples in dataset")
    
    # Group by stem type
    drums = metro_samples[metro_samples['stem_type'] == 'drums']
    bass = metro_samples[metro_samples['stem_type'] == 'bass'] 
    synths = metro_samples[metro_samples['stem_type'] == 'synths']
    
    print(f"🥁 Drums: {len(drums)} samples")
    print(f"🎸 Bass: {len(bass)} samples") 
    print(f"🎹 Synths: {len(synths)} samples")
    
    return {
        'drums': drums,
        'bass': bass,
        'synths': synths
    }

def load_audio_file(file_path, duration=4):
    """Load a real audio file from our dataset"""
    try:
        full_path = os.path.join("dataset_12GB", file_path)
        if os.path.exists(full_path):
            # Load the actual audio file
            audio, sr = librosa.load(full_path, sr=44100, duration=duration)
            
            # Pad to exact duration if needed
            target_length = int(44100 * duration)
            if len(audio) < target_length:
                audio = np.pad(audio, (0, target_length - len(audio)))
            else:
                audio = audio[:target_length]
            
            # Normalize
            if np.max(np.abs(audio)) > 0:
                audio = audio / np.max(np.abs(audio)) * 0.8
            
            print(f"✅ Loaded real audio: {file_path}")
            return audio
        else:
            print(f"❌ File not found: {full_path}")
            return None
    except Exception as e:
        print(f"❌ Error loading {file_path}: {e}")
        return None

def create_metro_track_from_real_samples():
    """Create a Metro Boomin track using REAL samples from our dataset"""
    
    print("🎵 Creating Metro Boomin track from REAL collected samples...")
    
    # Load our real Metro samples
    samples = load_real_metro_samples()
    if not samples:
        return None
    
    duration = 4  # 4 second track
    sample_rate = 44100
    
    # Initialize empty track
    mixed_track = np.zeros(int(sample_rate * duration))
    
    # Add drums from real Metro samples
    if len(samples['drums']) > 0:
        drum_sample = samples['drums'].iloc[random.randint(0, len(samples['drums'])-1)]
        drums_audio = load_audio_file(drum_sample['file_path'], duration)
        if drums_audio is not None:
            mixed_track += drums_audio * 0.8
            print(f"🥁 Added real Metro drums: {drum_sample['file_path']}")
    
    # Add bass from real Metro samples  
    if len(samples['bass']) > 0:
        bass_sample = samples['bass'].iloc[random.randint(0, len(samples['bass'])-1)]
        bass_audio = load_audio_file(bass_sample['file_path'], duration)
        if bass_audio is not None:
            mixed_track += bass_audio * 0.9
            print(f"🎸 Added real Metro bass: {bass_sample['file_path']}")
    
    # Add synths from real Metro samples
    if len(samples['synths']) > 0:
        synth_sample = samples['synths'].iloc[random.randint(0, len(samples['synths'])-1)]
        synths_audio = load_audio_file(synth_sample['file_path'], duration)
        if synths_audio is not None:
            mixed_track += synths_audio * 0.6
            print(f"🎹 Added real Metro synths: {synth_sample['file_path']}")
    
    # Normalize final mix
    if np.max(np.abs(mixed_track)) > 0:
        mixed_track = mixed_track / np.max(np.abs(mixed_track)) * 0.8
    
    return mixed_track

def save_real_metro_track():
    """Generate and save a Metro track using real samples"""
    
    print("🤖 Real Sample AI Generator")
    print("🎯 Using ACTUAL collected Metro Boomin samples")
    print("=" * 50)
    
    # Create track from real samples
    metro_track = create_metro_track_from_real_samples()
    
    if metro_track is None:
        print("❌ Failed to create track from real samples")
        return
    
    # Save the track
    output_path = "public/ai_generated_samples/metro_real_samples.wav"
    
    try:
        # Convert to 16-bit PCM
        audio_16bit = (metro_track * 32767).astype(np.int16)
        wavfile.write(output_path, 44100, audio_16bit)
        print(f"💾 Saved real sample track to: {output_path}")
        
        # Create metadata
        metadata = {
            "filename": "metro_real_samples.wav",
            "producer": "metro", 
            "stemType": "full",
            "duration": 4,
            "bpm": 140,
            "key": "A minor",
            "generated_by": "real_collected_samples",
            "description": "Metro Boomin track created from REAL samples in our 12GB dataset"
        }
        
        # Save metadata
        with open("public/ai_generated_samples/metro_real_samples.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        print("✅ Metro Boomin track created from REAL collected samples!")
        print(f"📁 File: {output_path}")
        print(f"🎵 Made from: Actual Metro Boomin samples from our dataset")
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving track: {e}")
        return False

if __name__ == "__main__":
    save_real_metro_track()


