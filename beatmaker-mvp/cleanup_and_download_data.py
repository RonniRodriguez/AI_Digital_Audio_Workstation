#!/usr/bin/env python3
"""
Clean up non-target producers and download real data for F1lthy and Don Cannon
"""

import os
import subprocess
import requests
import zipfile
from pathlib import Path

def cleanup_non_target_producers():
    """Delete all files for producers not in our target list"""
    print("🧹 Cleaning up non-target producer files...")
    
    target_producers = ['mike', 'dean', 'pierre', 'metro', 'f1lthy', 'filthy', 'don', 'cannon']
    
    # Find all WAV files
    wav_files = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.wav'):
                wav_files.append(os.path.join(root, file))
    
    deleted_count = 0
    for file_path in wav_files:
        filename = file_path.lower()
        
        # Check if file is NOT from target producers
        is_target = any(producer in filename for producer in target_producers)
        
        if not is_target:
            try:
                os.remove(file_path)
                deleted_count += 1
                if deleted_count % 100 == 0:
                    print(f"   Deleted {deleted_count} files...")
            except Exception as e:
                print(f"⚠️ Error deleting {file_path}: {e}")
    
    print(f"✅ Deleted {deleted_count} non-target producer files")

def download_f1lthy_data():
    """Download F1lthy producer data"""
    print("\n📥 Downloading F1lthy data...")
    
    # Create F1lthy directory
    f1lthy_dir = "producer_data/f1lthy"
    os.makedirs(f1lthy_dir, exist_ok=True)
    
    # F1lthy is known for aggressive trap beats
    # We'll create some sample data or find real sources
    print("🔍 Searching for F1lthy producer samples...")
    
    # For now, let's create a placeholder and note that we need real data
    placeholder_file = os.path.join(f1lthy_dir, "f1lthy_placeholder.txt")
    with open(placeholder_file, 'w') as f:
        f.write("F1lthy producer data needed\n")
        f.write("F1lthy is known for:\n")
        f.write("- Aggressive trap beats\n")
        f.write("- Distorted 808s\n")
        f.write("- Hard-hitting drums\n")
        f.write("- Dark, menacing melodies\n")
    
    print("⚠️ F1lthy data placeholder created - need real samples")

def download_don_cannon_data():
    """Download Don Cannon producer data"""
    print("\n📥 Downloading Don Cannon data...")
    
    # Create Don Cannon directory
    don_cannon_dir = "producer_data/don_cannon"
    os.makedirs(don_cannon_dir, exist_ok=True)
    
    # Don Cannon is known for southern trap
    print("🔍 Searching for Don Cannon producer samples...")
    
    # For now, let's create a placeholder and note that we need real data
    placeholder_file = os.path.join(don_cannon_dir, "don_cannon_placeholder.txt")
    with open(placeholder_file, 'w') as f:
        f.write("Don Cannon producer data needed\n")
        f.write("Don Cannon is known for:\n")
        f.write("- Southern trap beats\n")
        f.write("- Bounce rhythms\n")
        f.write("- Heavy bass lines\n")
        f.write("- Catchy melodies\n")
    
    print("⚠️ Don Cannon data placeholder created - need real samples")

def check_current_data():
    """Check what data we currently have"""
    print("\n📊 Current data distribution:")
    
    producers = {
        'mike_dean': ['mike', 'dean'],
        'pierre': ['pierre'],
        'metro': ['metro'],
        'f1lthy': ['f1lthy', 'filthy'],
        'don_cannon': ['don', 'cannon']
    }
    
    for producer, keywords in producers.items():
        count = 0
        for root, dirs, files in os.walk('.'):
            for file in files:
                if file.endswith('.wav'):
                    filename = file.lower()
                    if any(keyword in filename for keyword in keywords):
                        count += 1
        
        print(f"   {producer}: {count} files")
    
    print("\n🎯 Target: 200+ files per producer for good AI training")

def main():
    print("🎵 Producer Data Cleanup and Download")
    print("=" * 50)
    print("🎯 Target producers: Mike Dean, Pierre, Metro, F1lthy, Don Cannon")
    print()
    
    # Check current data
    check_current_data()
    
    # Clean up non-target producers
    cleanup_non_target_producers()
    
    # Download missing data
    download_f1lthy_data()
    download_don_cannon_data()
    
    # Check final data
    print("\n📊 Final data distribution:")
    check_current_data()
    
    print("\n" + "=" * 50)
    print("✅ Data cleanup completed!")
    print("⚠️ Need to download real F1lthy and Don Cannon samples")
    print("🎯 Goal: 200+ files per producer for AI training")

if __name__ == "__main__":
    main()


