#!/usr/bin/env python3
"""
Download REAL NSynth Dataset
Actually downloads real audio files from Google's NSynth dataset
"""

import os
import requests
import tarfile
import json
from tqdm import tqdm

def download_nsynth():
    """Download the actual NSynth dataset"""
    print("🎵 Downloading REAL NSynth Dataset from Google...")
    print("⚠️  This will download ~4GB of real audio data")
    print("=" * 60)
    
    # NSynth dataset URL (using the test set which is smaller)
    nsynth_url = "http://download.magenta.tensorflow.org/datasets/nsynth/nsynth-test.jsonwav.tar.gz"
    
    # Create directory
    os.makedirs("real_dataset", exist_ok=True)
    
    # Download the file
    print("📥 Downloading NSynth test set (4.5GB)...")
    response = requests.get(nsynth_url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    
    tar_path = "real_dataset/nsynth-test.tar.gz"
    
    with open(tar_path, 'wb') as file:
        with tqdm(total=total_size, unit='B', unit_scale=True, desc="Downloading") as pbar:
            for chunk in response.iter_content(chunk_size=8192):
                file.write(chunk)
                pbar.update(len(chunk))
    
    print("✅ Download complete!")
    
    # Extract the tar file
    print("📦 Extracting audio files...")
    with tarfile.open(tar_path, 'r:gz') as tar:
        tar.extractall("real_dataset/")
    
    print("✅ Extraction complete!")
    
    # Check what we got
    audio_dir = "real_dataset/nsynth-test/audio"
    if os.path.exists(audio_dir):
        wav_files = [f for f in os.listdir(audio_dir) if f.endswith('.wav')]
        print(f"✅ Found {len(wav_files)} REAL audio files!")
        
        # Show first 5 files
        print("\n🎵 Sample files:")
        for f in wav_files[:5]:
            file_size = os.path.getsize(os.path.join(audio_dir, f)) / 1024
            print(f"   - {f} ({file_size:.1f} KB)")
    
    # Clean up tar file
    if os.path.exists(tar_path):
        os.remove(tar_path)
        print("🧹 Cleaned up download file")
    
    return True

def organize_for_training():
    """Organize NSynth files for our training"""
    print("\n📂 Organizing files for training...")
    
    source_dir = "real_dataset/nsynth-test/audio"
    target_dir = "real_metro_dataset"
    
    if not os.path.exists(source_dir):
        print("❌ NSynth audio directory not found!")
        return
    
    # Load metadata
    metadata_path = "real_dataset/nsynth-test/examples.json"
    if os.path.exists(metadata_path):
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
    else:
        metadata = {}
    
    # Create organized structure
    os.makedirs(f"{target_dir}/bass", exist_ok=True)
    os.makedirs(f"{target_dir}/drums", exist_ok=True)
    os.makedirs(f"{target_dir}/synths", exist_ok=True)
    os.makedirs(f"{target_dir}/fx", exist_ok=True)
    
    # Organize files by instrument family
    wav_files = [f for f in os.listdir(source_dir) if f.endswith('.wav')]
    
    for i, wav_file in enumerate(wav_files[:500]):  # Use first 500 files
        file_id = wav_file.replace('.wav', '')
        
        # Get instrument family from metadata if available
        if file_id in metadata:
            family = metadata[file_id].get('instrument_family_str', 'synth')
            
            if 'bass' in family.lower():
                category = 'bass'
            elif 'drum' in family.lower() or 'percussion' in family.lower():
                category = 'drums'
            elif 'vocal' in family.lower() or 'fx' in family.lower():
                category = 'fx'
            else:
                category = 'synths'
        else:
            # Default categorization based on file number
            category = ['drums', 'bass', 'synths', 'fx'][i % 4]
        
        # Copy file
        source = os.path.join(source_dir, wav_file)
        target = os.path.join(target_dir, category, f"metro_{category}_{i:04d}.wav")
        
        import shutil
        shutil.copy2(source, target)
        
        if i % 50 == 0:
            print(f"   Organized {i} files...")
    
    # Count final organization
    for category in ['drums', 'bass', 'synths', 'fx']:
        cat_dir = os.path.join(target_dir, category)
        if os.path.exists(cat_dir):
            count = len([f for f in os.listdir(cat_dir) if f.endswith('.wav')])
            print(f"✅ {category}: {count} real audio files")
    
    print(f"\n🎉 Real dataset ready in: {target_dir}/")

def main():
    print("🚀 NSynth Real Dataset Downloader")
    print("=" * 60)
    
    # Check if already downloaded
    if os.path.exists("real_dataset/nsynth-test/audio"):
        print("✅ NSynth already downloaded!")
        organize_for_training()
    else:
        # Download NSynth
        if download_nsynth():
            organize_for_training()
        else:
            print("❌ Failed to download NSynth")

if __name__ == "__main__":
    main()


