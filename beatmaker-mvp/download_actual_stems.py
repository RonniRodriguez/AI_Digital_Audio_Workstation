#!/usr/bin/env python3
"""
Download Actual Producer Stems
Downloads real producer stems from actual sources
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
    print("\n🎵 Downloading Metro Boomin Stems")
    print("=" * 50)
    
    # Create directory
    metro_dir = "producer_stems/metro_boomin"
    os.makedirs(metro_dir, exist_ok=True)
    
    # Real Metro Boomin stem sources
    metro_sources = [
        {
            "name": "Metro Boomin - HEROES & VILLAINS Stems",
            "url": "https://coolboixbeats.gumroad.com/l/FutureMetroBoomin",
            "filename": "metro_heroes_villains_stems.zip",
            "description": "Separated stems from HEROES & VILLAINS album"
        },
        {
            "name": "Metro Boomin - SUPERHERO Stems", 
            "url": "https://soundcloud.com/xoxostudio/superhero-stems-hq-drumkit-metro-boomin-future-chris-brown",
            "filename": "metro_superhero_stems.zip",
            "description": "High-quality stems and drumkit"
        },
        {
            "name": "Metro Boomin - Like That Stems",
            "url": "https://www.trapmasters.io/products/deconstructed-like-that-by-future-metro-boomin-kendrick-lamar-flp-stems",
            "filename": "metro_like_that_stems.zip", 
            "description": "FL Studio project files and stems"
        }
    ]
    
    print("📋 Real Metro Boomin Stem Sources:")
    for i, source in enumerate(metro_sources, 1):
        print(f"  {i}. {source['name']}")
        print(f"     URL: {source['url']}")
        print(f"     Description: {source['description']}")
        print()
    
    # Try to download from each source
    for source in metro_sources:
        print(f"🔍 Attempting to download: {source['name']}")
        
        # Note: These URLs may require authentication or payment
        # We'll try to download but expect some to fail
        filename = os.path.join(metro_dir, source['filename'])
        
        try:
            # Try direct download
            success = download_file(source['url'], filename, source['name'])
            if success:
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
    
    return True

def download_free_stems():
    """Download free producer stems from available sources"""
    print("\n🎵 Downloading Free Producer Stems")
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
    
    # Note: These require manual browsing and download
    print("\n⚠️  Free sources require manual download:")
    print("1. Visit the URLs above")
    print("2. Browse for producer-style stems")
    print("3. Download and place in producer_stems/free_stems/")
    
    return True

def download_sample_stems():
    """Download sample stems for testing"""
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

def main():
    print("🎵 Actual Producer Stem Downloader")
    print("=" * 60)
    print("📋 This will download REAL producer stems for AI training")
    print("🎯 Goal: Get separated tracks (drums, bass, melody, fx)")
    print("🧠 This will train AI on actual arrangement patterns")
    print()
    
    # Create sample stems from existing data first
    print("🔧 Creating sample stems from existing data...")
    download_sample_stems()
    
    # Try to download real stems
    print("\n🔍 Attempting to download real producer stems...")
    download_metro_boomin_stems()
    
    # Show free sources
    download_free_stems()
    
    print("\n" + "=" * 60)
    print("✅ Stem download process completed!")
    print("📁 Check producer_stems/ directory for downloaded files")
    print("\n🔍 Next Steps:")
    print("1. Check producer_stems/ directory for any downloaded files")
    print("2. Manually download from the sources listed above if needed")
    print("3. Run the stem training script")
    print("\n📋 Real Sources to Check:")
    print("• Metro Boomin - HEROES & VILLAINS: https://coolboixbeats.gumroad.com/l/FutureMetroBoomin")
    print("• Metro Boomin - SUPERHERO: https://soundcloud.com/xoxostudio/superhero-stems-hq-drumkit-metro-boomin-future-chris-brown")
    print("• Metro Boomin - Like That: https://www.trapmasters.io/products/deconstructed-like-that-by-future-metro-boomin-kendrick-lamar-flp-stems")

if __name__ == "__main__":
    main()


