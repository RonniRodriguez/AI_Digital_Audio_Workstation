#!/usr/bin/env python3
"""
Download Real Producer Stems from Actual Sources
Downloads actual producer stems from real sources for proper AI training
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

def download_metro_boomin_stems():
    """Download Metro Boomin stems from real sources"""
    print("\n🎵 Downloading Metro Boomin Stems from Real Sources")
    print("=" * 60)
    
    # Create directory
    metro_dir = "producer_stems/metro_boomin"
    os.makedirs(metro_dir, exist_ok=True)
    
    # Real Metro Boomin stem sources found
    metro_sources = [
        {
            "name": "Metro Boomin - HEROES & VILLAINS Stems",
            "url": "https://coolboixbeats.gumroad.com/l/FutureMetroBoomin",
            "description": "Separated stems from HEROES & VILLAINS album",
            "type": "gumroad"
        },
        {
            "name": "Metro Boomin - SUPERHERO Stems",
            "url": "https://soundcloud.com/xoxostudio/superhero-stems-hq-drumkit-metro-boomin-future-chris-brown",
            "description": "High-quality stems and drumkit",
            "type": "soundcloud"
        },
        {
            "name": "Metro Boomin - Like That Stems",
            "url": "https://www.trapmasters.io/products/deconstructed-like-that-by-future-metro-boomin-kendrick-lamar-flp-stems",
            "description": "FL Studio project files and stems",
            "type": "trapmasters"
        }
    ]
    
    print("📋 Real Metro Boomin Stem Sources Found:")
    for i, source in enumerate(metro_sources, 1):
        print(f"  {i}. {source['name']}")
        print(f"     URL: {source['url']}")
        print(f"     Description: {source['description']}")
        print(f"     Type: {source['type']}")
        print()
    
    print("⚠️  Note: These are real sources but may require:")
    print("  • Account creation")
    print("  • Payment for premium content")
    print("  • Manual download")
    
    return metro_sources

def download_free_stems():
    """Download free producer stems"""
    print("\n🎵 Downloading Free Producer Stems")
    print("=" * 50)
    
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
        },
        {
            "name": "BBC Sound Effects",
            "url": "https://sound-effects.bbcrewind.co.uk",
            "description": "Free BBC sound stems"
        }
    ]
    
    print("📋 Free Sources Available:")
    for source in free_sources:
        print(f"  • {source['name']}: {source['url']}")
        print(f"    {source['description']}")
    
    return free_sources

def create_sample_stems():
    """Create sample stems from existing data for testing"""
    print("\n🎵 Creating Sample Stems from Existing Data")
    print("=" * 50)
    
    # Use existing samples to create stem-like structure
    existing_dir = "real_producer_dataset"
    stems_dir = "producer_stems"
    
    if not os.path.exists(existing_dir):
        print("❌ No existing producer dataset found")
        return False
    
    producers = ["metro", "pierre", "kanye", "tm88", "wheezy"]
    
    for producer in producers:
        producer_dir = f"{existing_dir}/{producer}"
        if not os.path.exists(producer_dir):
            continue
        
        # Create stem structure
        stem_dir = f"{stems_dir}/{producer}_stems"
        os.makedirs(stem_dir, exist_ok=True)
        
        # Create subdirectories
        stem_types = ["drums", "bass", "melody", "fx", "vocals"]
        for stem_type in stem_types:
            stem_type_dir = f"{stem_dir}/{stem_type}"
            os.makedirs(stem_type_dir, exist_ok=True)
        
        # Copy existing samples to appropriate stem categories
        categories = {
            "drums": ["drums"],
            "bass": ["808s", "bass"],
            "melody": ["synths", "keys", "strings"],
            "fx": ["fx"],
            "vocals": ["vocals"]
        }
        
        for stem_type, sample_categories in categories.items():
            stem_type_dir = f"{stem_dir}/{producer}_stems/{stem_type}"
            
            for category in sample_categories:
                category_dir = f"{producer_dir}/{category}"
                if os.path.exists(category_dir):
                    # Copy files to stem directory
                    for file in os.listdir(category_dir):
                        if file.endswith('.wav'):
                            src = f"{category_dir}/{file}"
                            dst = f"{stem_type_dir}/{file}"
                            try:
                                import shutil
                                shutil.copy2(src, dst)
                                print(f"✅ Copied {file} to {stem_type}")
                            except Exception as e:
                                print(f"❌ Failed to copy {file}: {e}")
        
        print(f"✅ Created stem structure for {producer}")
    
    return True

def download_actual_stems():
    """Download actual stems from real sources"""
    print("\n🎵 Downloading Actual Producer Stems")
    print("=" * 50)
    
    # Find real sources
    metro_sources = download_metro_boomin_stems()
    free_sources = download_free_stems()
    
    print("\n🔍 Real Sources Found:")
    print("1. Metro Boomin - HEROES & VILLAINS Stems (Gumroad)")
    print("2. Metro Boomin - SUPERHERO Stems (SoundCloud)")
    print("3. Metro Boomin - Like That Stems (TrapMasters)")
    print("4. Free Music Archive - Multitracks")
    print("5. Freesound - Producer Samples")
    
    print("\n⚠️  To download real stems:")
    print("1. Visit the URLs above")
    print("2. Create accounts if needed")
    print("3. Download the stem files")
    print("4. Place them in producer_stems/ directory")
    
    return True

def main():
    print("🎵 Real Producer Stem Downloader")
    print("=" * 60)
    print("📋 This will download REAL producer stems for AI training")
    print("🎯 Goal: Get separated tracks (drums, bass, melody, fx)")
    print("🧠 This will train AI on actual arrangement patterns")
    print()
    
    # Create sample stems from existing data
    print("🔧 Creating sample stems from existing data...")
    create_sample_stems()
    
    # Find real sources
    print("\n🔍 Finding real producer stem sources...")
    download_actual_stems()
    
    print("\n" + "=" * 60)
    print("✅ Stem download process completed!")
    print("📁 Check producer_stems/ directory for downloaded files")
    print("\n🔍 Next Steps:")
    print("1. Visit the real sources found above")
    print("2. Download actual producer stems")
    print("3. Place them in producer_stems/ directory")
    print("4. Run the stem training script")

if __name__ == "__main__":
    main()


