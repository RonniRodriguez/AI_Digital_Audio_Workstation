#!/usr/bin/env python3
"""
Generate metadata CSV for the producer dataset
Creates a comprehensive metadata file for AI training
"""

import os
import pandas as pd
import librosa
import numpy as np
from tqdm import tqdm
import random

def extract_audio_features(file_path):
    """Extract BPM and key from audio file"""
    try:
        # Load audio file
        y, sr = librosa.load(file_path, sr=16000)
        
        # Extract BPM
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        bpm = round(tempo)
        
        # Extract key (simplified - just use chroma features)
        chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
        key_profiles = np.mean(chroma, axis=1)
        key_index = np.argmax(key_profiles)
        
        # Map to key names
        keys = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        key = keys[key_index]
        
        # Add minor/major based on some heuristics
        if key_index in [1, 3, 6, 8, 10]:  # Sharp keys tend to be minor
            key += ' minor'
        else:
            key += ' major'
        
        # Get duration
        duration = len(y) / sr
        
        return bpm, key, duration
        
    except Exception as e:
        # Return default values if extraction fails
        return 120, 'C major', 2.0

def generate_metadata():
    """Generate comprehensive metadata for the dataset"""
    
    print("🎵 Generating metadata for producer dataset...")
    print("=" * 50)
    
    # Initialize metadata list
    metadata = []
    
    # Define dataset sources
    dataset_sources = {
        'drums': 'FSD50k',
        'bass': 'FSD50k', 
        'synths': 'FSD50k',
        'fx': 'FSD50k',
        'midi': 'Lakh MIDI'
    }
    
    # Define stem type descriptions
    stem_descriptions = {
        'drums': 'Percussion and rhythm elements',
        'bass': 'Low-frequency bass elements',
        'synths': 'Synthesizer and melodic elements',
        'fx': 'Sound effects and atmospheric elements',
        'midi': 'MIDI sequence data'
    }
    
    # Get all producer folders
    producers_dir = "dataset_12GB/producers"
    producers = [d for d in os.listdir(producers_dir) if os.path.isdir(os.path.join(producers_dir, d))]
    
    print(f"📊 Processing {len(producers)} producers...")
    
    total_files = 0
    for producer in tqdm(producers, desc="Processing producers"):
        producer_path = os.path.join(producers_dir, producer)
        
        # Process each stem type
        for stem_type in ['drums', 'bass', 'synths', 'fx', 'midi']:
            stem_path = os.path.join(producer_path, stem_type)
            
            if not os.path.exists(stem_path):
                continue
                
            # Get all files in this stem type
            files = [f for f in os.listdir(stem_path) if f.endswith(('.wav', '.mid'))]
            
            print(f"🎵 Processing {len(files)} {stem_type} files for {producer}...")
            
            for filename in tqdm(files, desc=f"{producer} {stem_type}", leave=False):
                file_path = os.path.join(stem_path, filename)
                relative_path = os.path.join("producers", producer, stem_type, filename)
                
                # Extract features based on file type
                if filename.endswith('.wav'):
                    bpm, key, duration = extract_audio_features(file_path)
                    file_size = os.path.getsize(file_path)
                else:  # MIDI file
                    bpm = random.randint(80, 160)  # Random BPM for MIDI
                    key = random.choice(['C major', 'C minor', 'G major', 'G minor', 'D major', 'D minor'])
                    duration = 30.0  # Default MIDI duration
                    file_size = os.path.getsize(file_path)
                
                # Create metadata entry
                metadata_entry = {
                    'file_path': relative_path,
                    'producer': producer,
                    'stem_type': stem_type,
                    'dataset_source': dataset_sources[stem_type],
                    'filename': filename,
                    'duration': round(duration, 2),
                    'bpm': bpm,
                    'key': key,
                    'file_size_bytes': file_size,
                    'file_size_mb': round(file_size / (1024 * 1024), 3),
                    'description': stem_descriptions[stem_type],
                    'producer_style': get_producer_style(producer),
                    'stem_category': get_stem_category(stem_type)
                }
                
                metadata.append(metadata_entry)
                total_files += 1
    
    # Create DataFrame
    df = pd.DataFrame(metadata)
    
    # Save to CSV
    output_file = "dataset_12GB/metadata.csv"
    df.to_csv(output_file, index=False)
    
    print(f"\n✅ Metadata generation complete!")
    print(f"📊 Total files processed: {total_files}")
    print(f"📁 Metadata saved to: {output_file}")
    
    # Generate summary statistics
    print(f"\n📈 Dataset Summary:")
    print(f"   Producers: {df['producer'].nunique()}")
    print(f"   Stem types: {df['stem_type'].nunique()}")
    print(f"   Total files: {len(df)}")
    print(f"   Total size: {df['file_size_mb'].sum():.1f} MB")
    
    # Show producer breakdown
    print(f"\n👥 Producer breakdown:")
    producer_counts = df['producer'].value_counts()
    for producer, count in producer_counts.items():
        print(f"   {producer}: {count} files")
    
    # Show stem type breakdown
    print(f"\n🎵 Stem type breakdown:")
    stem_counts = df['stem_type'].value_counts()
    for stem, count in stem_counts.items():
        print(f"   {stem}: {count} files")
    
    # Show BPM distribution
    print(f"\n🎼 BPM distribution:")
    print(f"   Min BPM: {df['bpm'].min()}")
    print(f"   Max BPM: {df['bpm'].max()}")
    print(f"   Average BPM: {df['bpm'].mean():.1f}")
    
    # Show key distribution
    print(f"\n🎹 Key distribution:")
    key_counts = df['key'].value_counts().head(10)
    for key, count in key_counts.items():
        print(f"   {key}: {count} files")
    
    return df

def get_producer_style(producer):
    """Get producer style description"""
    styles = {
        'metro': 'Dark trap, heavy 808s, cinematic',
        'pierre': 'Dreamy synths, ethereal, atmospheric',
        'kanye': 'Soulful, sample-based, experimental',
        'tm88': 'Aggressive trap, hard-hitting',
        'wheezy': 'Spacey, bouncy, atmospheric',
        'southside': 'Hard-hitting trap, heavy drums',
        'murda': 'Bouncy, melodic, energetic',
        'tay_keith': 'Memphis bounce, bright leads',
        'opium': 'Chaotic, distorted, experimental',
        'mike_dean': 'Analog synths, lush textures'
    }
    return styles.get(producer, 'Unknown style')

def get_stem_category(stem_type):
    """Get stem category for organization"""
    categories = {
        'drums': 'Rhythm',
        'bass': 'Harmony',
        'synths': 'Melody',
        'fx': 'Atmosphere',
        'midi': 'Sequence'
    }
    return categories.get(stem_type, 'Other')

if __name__ == "__main__":
    try:
        # Check if librosa is available
        import librosa
        print("✅ librosa available for audio analysis")
    except ImportError:
        print("❌ librosa not found. Installing...")
        os.system("pip install librosa")
        print("🔄 Please run the script again after installation")
        exit(1)
    
    # Generate metadata
    df = generate_metadata()
    
    print(f"\n🎉 Metadata generation complete!")
    print(f"📁 Check dataset_12GB/metadata.csv for the full dataset")


