#!/usr/bin/env python3
"""
Download Metro Boomin Stems
Downloads real Metro Boomin stems from multiple sources
"""

import os
import requests
import zipfile
import json
from pathlib import Path
import time
from tqdm import tqdm
import subprocess

def download_file(url, filename, description="file"):
    """Download a file with progress bar"""
    print(f"📥 Downloading {description}...")
    print(f"🔗 URL: {url}")
    
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        with open(filename, 'wb') as f, tqdm(
            desc=description,
            total=total_size,
            unit='B',
            unit_scale=True,
            unit_divisor=1024,
        ) as pbar:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    pbar.update(len(chunk))
        
        print(f"✅ Downloaded: {filename}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to download {description}: {e}")
        return False

def download_metro_stems():
    """Download Metro Boomin stems from multiple sources"""
    print("\n🎵 Downloading Metro Boomin Stems")
    print("=" * 60)
    
    # Create directory
    metro_dir = "producer_stems/metro_boomin"
    os.makedirs(metro_dir, exist_ok=True)
    
    # Metro Boomin stem sources
    metro_sources = [
        {
            "name": "Metro Boomin - Not All Heroes Wear Capes Stems",
            "url": "https://coolboixbeats.gumroad.com/l/MetroBoomin-NOTALLHEROESWEARCAPES",
            "filename": "metro_not_all_heroes_stems.zip",
            "description": "Separated stems from Not All Heroes Wear Capes album"
        },
        {
            "name": "Metro Boomin - Heroes Loop Kit",
            "url": "https://loopshelter.com/products/heroes-metro-boomin-loop-kit-2024",
            "filename": "metro_heroes_loop_kit.zip",
            "description": "20 high-quality dark loops with stems"
        },
        {
            "name": "Metro Boomin - The Hills Mellow Trap Stems",
            "url": "https://primeloops.com/the-hills.html",
            "filename": "metro_hills_stems.zip",
            "description": "122 track stems for mellow trap"
        },
        {
            "name": "Metro Boomin - Free Drum Kit",
            "url": "https://kits4beats.com/metro-boomin-drum-kit-free-download/",
            "filename": "metro_free_drum_kit.zip",
            "description": "Free drum kit with 808s, kicks, snares, hi-hats"
        },
        {
            "name": "Metro Boomin - Free Drum Kit (Your Local Musician)",
            "url": "https://www.yourlocalmusician.com/free-sample-packs/metro-boomin-drum-kit/",
            "filename": "metro_free_drum_kit_2.zip",
            "description": "33 808s, 18 claps, 12 crashes, 44 FX, 35 hi-hats"
        },
        {
            "name": "Metro Boomin - Free Drum Kit (SoundPacks)",
            "url": "https://soundpacks.com/free-sound-packs/metro-boomin-drum-kit/",
            "filename": "metro_free_drum_kit_3.zip",
            "description": "258 samples with 808s, claps, crashes, FX, hi-hats"
        }
    ]
    
    print("📋 Metro Boomin Stem Sources:")
    for i, source in enumerate(metro_sources, 1):
        print(f"  {i}. {source['name']}")
        print(f"     URL: {source['url']}")
        print(f"     Description: {source['description']}")
        print()
    
    # Try to download from each source
    downloaded_count = 0
    for source in metro_sources:
        print(f"🔍 Attempting to download: {source['name']}")
        
        filename = os.path.join(metro_dir, source['filename'])
        
        try:
            # Try direct download
            success = download_file(source['url'], filename, source['name'])
            if success:
                downloaded_count += 1
                # Try to extract if it's a zip
                if filename.endswith('.zip'):
                    extract_dir = os.path.join(metro_dir, "extracted")
                    os.makedirs(extract_dir, exist_ok=True)
                    try:
                        with zipfile.ZipFile(filename, 'r') as zip_ref:
                            zip_ref.extractall(extract_dir)
                        print(f"✅ Extracted to: {extract_dir}")
                    except Exception as e:
                        print(f"⚠️  Could not extract {filename}: {e}")
        except Exception as e:
            print(f"⚠️  Could not download {source['name']}: {e}")
            print("   This may require manual download or payment")
    
    print(f"\n✅ Downloaded {downloaded_count} files from {len(metro_sources)} sources")
    return downloaded_count > 0

def download_free_stems():
    """Download free stems from available sources"""
    print("\n🎵 Downloading Free Stems")
    print("=" * 50)
    
    # Create directory
    free_dir = "producer_stems/free_stems"
    os.makedirs(free_dir, exist_ok=True)
    
    # Free stem sources
    free_sources = [
        {
            "name": "Free Music Archive - Multitracks",
            "url": "https://freemusicarchive.org/music",
            "description": "Free multitrack recordings"
        },
        {
            "name": "Freesound - Producer Samples",
            "url": "https://freesound.org",
            "description": "Free producer-style samples"
        }
    ]
    
    print("📋 Free Sources Available:")
    for source in free_sources:
        print(f"  • {source['name']}: {source['url']}")
        print(f"    {source['description']}")
    
    print("\n⚠️  Free sources require manual download:")
    print("1. Visit the URLs above")
    print("2. Browse for producer-style stems")
    print("3. Download and place in producer_stems/free_stems/")
    
    return True

def main():
    print("🎵 Metro Boomin Stem Downloader")
    print("=" * 60)
    print("📋 This will download REAL Metro Boomin stems for AI training")
    print("🎯 Goal: Get separated tracks (drums, bass, melody, fx)")
    print("🧠 This will train AI on actual arrangement patterns")
    print()
    
    # Download Metro Boomin stems
    success = download_metro_stems()
    
    # Show free sources
    download_free_stems()
    
    print("\n" + "=" * 60)
    print("✅ Metro Boomin stem download process completed!")
    print("📁 Check producer_stems/metro_boomin/ directory for downloaded files")
    
    if success:
        print("🎵 Successfully downloaded Metro Boomin stems!")
        print("🔍 Next Steps:")
        print("1. Check producer_stems/metro_boomin/extracted/ for stem files")
        print("2. Organize stems into drums, bass, melody, fx categories")
        print("3. Run the stem training script")
    else:
        print("⚠️  No stems were downloaded automatically")
        print("🔍 Manual steps needed:")
        print("1. Visit the URLs listed above")
        print("2. Download stems manually")
        print("3. Place them in producer_stems/metro_boomin/ directory")
        print("4. Run the stem training script")

if __name__ == "__main__":
    main()


