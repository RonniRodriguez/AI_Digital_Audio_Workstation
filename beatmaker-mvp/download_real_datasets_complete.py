#!/usr/bin/env python3
"""
Download REAL Audio Datasets and Organize for All Producers
Downloads NSynth and organizes into producer folders with real audio
"""

import os
import requests
import tarfile
import json
import shutil
from tqdm import tqdm
import random
import numpy as np

# Producer names from your original setup
PRODUCERS = ["metro", "pierre", "kanye", "tm88", "wheezy", "southside", "murda", "tay_keith", "opium", "mike_dean"]

def download_nsynth():
    """Download the REAL NSynth dataset from Google"""
    print("🎵 Downloading REAL NSynth Dataset...")
    print("⚠️  This will download 4.5GB of real instrument audio")
    print("=" * 70)
    
    # NSynth test set (smaller than full dataset but still real)
    nsynth_url = "http://download.magenta.tensorflow.org/datasets/nsynth/nsynth-test.jsonwav.tar.gz"
    
    # Create temp directory
    os.makedirs("temp_download", exist_ok=True)
    tar_path = "temp_download/nsynth-test.tar.gz"
    
    # Check if already downloaded
    if os.path.exists("temp_download/nsynth-test/audio"):
        print("✅ NSynth already downloaded, using existing files")
        return True
    
    try:
        # Download with progress bar
        print("📥 Downloading from Google's servers...")
        response = requests.get(nsynth_url, stream=True)
        total_size = int(response.headers.get('content-length', 0))
        
        with open(tar_path, 'wb') as file:
            with tqdm(total=total_size, unit='B', unit_scale=True, desc="Downloading") as pbar:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        file.write(chunk)
                        pbar.update(len(chunk))
        
        print("✅ Download complete!")
        
        # Extract
        print("📦 Extracting real audio files...")
        with tarfile.open(tar_path, 'r:gz') as tar:
            tar.extractall("temp_download/")
        
        print("✅ Extraction complete!")
        
        # Clean up tar
        os.remove(tar_path)
        return True
        
    except Exception as e:
        print(f"❌ Error downloading NSynth: {e}")
        return False

def download_freesound_samples():
    """Download additional samples from Freesound (requires API key)"""
    print("\n🎵 Downloading additional samples from Freesound...")
    
    # For now, we'll use NSynth as primary source
    # Freesound requires API key registration
    print("ℹ️  Using NSynth as primary source (Freesound requires API key)")
    return True

def organize_real_dataset():
    """Organize real audio files into producer folders"""
    print("\n📂 Organizing REAL audio into producer folders...")
    print("=" * 70)
    
    # Source directory
    source_dir = "temp_download/nsynth-test/audio"
    metadata_file = "temp_download/nsynth-test/examples.json"
    
    if not os.path.exists(source_dir):
        print("❌ Source audio not found!")
        return False
    
    # Load metadata to categorize sounds properly
    metadata = {}
    if os.path.exists(metadata_file):
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
        print(f"✅ Loaded metadata for {len(metadata)} samples")
    
    # Create main dataset directory
    dataset_root = "real_dataset_complete"
    os.makedirs(dataset_root, exist_ok=True)
    
    # Get all WAV files
    wav_files = [f for f in os.listdir(source_dir) if f.endswith('.wav')]
    print(f"📊 Found {len(wav_files)} real audio files to organize")
    
    # Categories based on real instrument types
    categories = {
        'drums': ['drum', 'percussion', 'snare', 'kick', 'hihat', 'cymbal'],
        'bass': ['bass', 'contrabass', 'tuba', 'synth_bass'],
        'synths': ['synth', 'synthesizer', 'pad', 'lead'],
        'keys': ['piano', 'keyboard', 'organ', 'electric_piano'],
        'strings': ['guitar', 'violin', 'cello', 'string'],
        'brass': ['brass', 'trumpet', 'saxophone', 'trombone'],
        'fx': ['mallet', 'flute', 'vocal', 'reed', 'other']
    }
    
    # Create structure for each producer
    for producer in PRODUCERS:
        producer_dir = os.path.join(dataset_root, "producers", producer)
        for category in categories.keys():
            os.makedirs(os.path.join(producer_dir, category), exist_ok=True)
    
    # Distribute files across producers
    file_counter = {producer: {cat: 0 for cat in categories.keys()} for producer in PRODUCERS}
    
    print("\n🔄 Organizing files by instrument type...")
    
    for i, wav_file in enumerate(tqdm(wav_files, desc="Processing")):
        file_id = wav_file.replace('.wav', '')
        
        # Determine category from metadata
        category = 'synths'  # default
        
        if file_id in metadata:
            instrument_family = metadata[file_id].get('instrument_family_str', '').lower()
            instrument_source = metadata[file_id].get('instrument_source_str', '').lower()
            
            # Smart categorization based on metadata
            if any(d in instrument_family for d in ['drum', 'percussion']):
                category = 'drums'
            elif 'bass' in instrument_family:
                category = 'bass'
            elif any(k in instrument_family for k in ['piano', 'keyboard', 'organ']):
                category = 'keys'
            elif any(s in instrument_family for s in ['guitar', 'string']):
                category = 'strings'
            elif 'brass' in instrument_family:
                category = 'brass'
            elif any(f in instrument_family for f in ['mallet', 'flute', 'vocal', 'reed']):
                category = 'fx'
            elif 'synth' in instrument_source or 'electronic' in instrument_source:
                category = 'synths'
        
        # Assign to producer (round-robin to ensure even distribution)
        producer = PRODUCERS[i % len(PRODUCERS)]
        
        # Copy file with new name
        source_path = os.path.join(source_dir, wav_file)
        target_filename = f"{producer}_{category}_{file_counter[producer][category]:04d}.wav"
        target_path = os.path.join(dataset_root, "producers", producer, category, target_filename)
        
        shutil.copy2(source_path, target_path)
        file_counter[producer][category] += 1
    
    # Create metadata for our dataset
    print("\n📊 Creating dataset metadata...")
    
    dataset_metadata = {
        "name": "Real Audio Dataset",
        "total_files": len(wav_files),
        "producers": PRODUCERS,
        "categories": list(categories.keys()),
        "source": "NSynth by Google Magenta",
        "sample_rate": 16000,
        "duration": "4 seconds per sample",
        "distribution": {}
    }
    
    # Count distribution
    for producer in PRODUCERS:
        producer_total = 0
        producer_stats = {}
        for category in categories.keys():
            count = file_counter[producer][category]
            producer_stats[category] = count
            producer_total += count
        
        dataset_metadata["distribution"][producer] = {
            "total": producer_total,
            "breakdown": producer_stats
        }
    
    # Save metadata
    with open(os.path.join(dataset_root, "dataset_info.json"), 'w') as f:
        json.dump(dataset_metadata, f, indent=2)
    
    # Print summary
    print("\n✅ Dataset Organization Complete!")
    print("=" * 70)
    print(f"📁 Dataset location: {dataset_root}/")
    print(f"🎵 Total files: {len(wav_files)}")
    print(f"👥 Producers: {len(PRODUCERS)}")
    print("\n📊 Distribution per producer:")
    
    for producer in PRODUCERS[:3]:  # Show first 3 as example
        stats = dataset_metadata["distribution"][producer]
        print(f"\n  {producer.upper()}:")
        print(f"    Total: {stats['total']} files")
        for cat, count in stats['breakdown'].items():
            if count > 0:
                print(f"    - {cat}: {count} files")
    
    print("\n  ... and 7 more producers")
    
    return dataset_root

def create_sample_metadata_csv(dataset_root):
    """Create a CSV metadata file for easy access"""
    print("\n📝 Creating metadata CSV...")
    
    import pandas as pd
    
    metadata_list = []
    
    producers_dir = os.path.join(dataset_root, "producers")
    
    for producer in PRODUCERS:
        producer_dir = os.path.join(producers_dir, producer)
        if not os.path.exists(producer_dir):
            continue
            
        for category in os.listdir(producer_dir):
            category_dir = os.path.join(producer_dir, category)
            if not os.path.isdir(category_dir):
                continue
                
            for wav_file in os.listdir(category_dir):
                if wav_file.endswith('.wav'):
                    metadata_list.append({
                        'file_path': os.path.join("producers", producer, category, wav_file),
                        'producer': producer,
                        'stem_type': category,
                        'filename': wav_file,
                        'duration': 4.0,
                        'sample_rate': 16000,
                        'format': 'wav'
                    })
    
    # Create DataFrame and save
    df = pd.DataFrame(metadata_list)
    csv_path = os.path.join(dataset_root, "metadata.csv")
    df.to_csv(csv_path, index=False)
    
    print(f"✅ Created metadata.csv with {len(metadata_list)} entries")
    return csv_path

def cleanup_temp_files():
    """Clean up temporary download files"""
    print("\n🧹 Cleaning up temporary files...")
    
    if os.path.exists("temp_download"):
        shutil.rmtree("temp_download")
        print("✅ Temporary files cleaned")

def main():
    print("🚀 Real Dataset Downloader & Organizer")
    print("=" * 70)
    
    # Step 1: Download real audio
    if not download_nsynth():
        print("❌ Failed to download dataset")
        return
    
    # Step 2: Download additional samples (optional)
    download_freesound_samples()
    
    # Step 3: Organize into producer folders
    dataset_root = organize_real_dataset()
    
    if dataset_root:
        # Step 4: Create metadata CSV
        create_sample_metadata_csv(dataset_root)
        
        # Step 5: Clean up
        cleanup_temp_files()
        
        print("\n🎉 SUCCESS! Real dataset ready for AI training!")
        print(f"📁 Location: {dataset_root}/")
        print("🎵 Contains REAL instrument sounds, not beeps!")
        print("\n🚀 Next steps:")
        print("   1. Use this dataset to train your AI models")
        print("   2. The audio files are real recordings from Google's NSynth")
        print("   3. Each producer has a balanced mix of instruments")
    else:
        print("❌ Failed to organize dataset")

if __name__ == "__main__":
    main()


