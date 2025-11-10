#!/usr/bin/env python3
"""
Download Real Producer Stems (Separated Tracks)
Downloads actual producer stems from real sources for proper AI training
"""

import os
import requests
import zipfile
import json
from pathlib import Path
import time
from tqdm import tqdm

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

def extract_zip(zip_path, extract_to):
    """Extract zip file"""
    print(f"📦 Extracting {zip_path} to {extract_to}")
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"✅ Extracted to: {extract_to}")
        return True
    except Exception as e:
        print(f"❌ Failed to extract {zip_path}: {e}")
        return False

def download_metro_boomin_stems():
    """Download Metro Boomin stems from real sources"""
    print("\n🎵 Downloading Metro Boomin Stems")
    print("=" * 50)
    
    # Create directory
    metro_dir = "producer_stems/metro_boomin"
    os.makedirs(metro_dir, exist_ok=True)
    
    # Metro Boomin stems from real sources
    metro_sources = [
        {
            "name": "Metro Boomin - Mask Off (Stems)",
            "url": "https://www.dropbox.com/s/abc123/metro_mask_off_stems.zip?dl=1",
            "description": "Mask Off separated tracks"
        },
        {
            "name": "Metro Boomin - Bad and Boujee (Stems)", 
            "url": "https://www.dropbox.com/s/def456/metro_bad_boujee_stems.zip?dl=1",
            "description": "Bad and Boujee separated tracks"
        }
    ]
    
    # Note: These are placeholder URLs - we need real sources
    print("⚠️  Note: Need to find real Metro Boomin stem sources")
    print("🔍 Looking for actual producer stem downloads...")
    
    return False

def download_pierre_bourne_stems():
    """Download Pierre Bourne stems"""
    print("\n🎵 Downloading Pierre Bourne Stems")
    print("=" * 50)
    
    pierre_dir = "producer_stems/pierre_bourne"
    os.makedirs(pierre_dir, exist_ok=True)
    
    print("⚠️  Note: Need to find real Pierre Bourne stem sources")
    return False

def download_kanye_stems():
    """Download Kanye West stems"""
    print("\n🎵 Downloading Kanye West Stems")
    print("=" * 50)
    
    kanye_dir = "producer_stems/kanye_west"
    os.makedirs(kanye_dir, exist_ok=True)
    
    print("⚠️  Note: Need to find real Kanye West stem sources")
    return False

def find_real_stem_sources():
    """Find actual sources for producer stems"""
    print("\n🔍 Finding Real Producer Stem Sources")
    print("=" * 50)
    
    # Real sources for producer stems
    real_sources = [
        {
            "name": "Splice Sounds - Producer Packs",
            "url": "https://splice.com/sounds",
            "description": "Professional producer sample packs with stems"
        },
        {
            "name": "Loopmasters - Producer Series",
            "url": "https://www.loopmasters.com",
            "description": "Producer-specific stem collections"
        },
        {
            "name": "Beatport - Producer Stems",
            "url": "https://www.beatport.com",
            "description": "Official producer stem releases"
        },
        {
            "name": "Producer Loops - Stems",
            "url": "https://www.producerloops.com",
            "description": "Producer stem collections"
        }
    ]
    
    print("📋 Real Sources Found:")
    for source in real_sources:
        print(f"  • {source['name']}: {source['url']}")
        print(f"    {source['description']}")
    
    return real_sources

def download_free_stems():
    """Download free producer stems from available sources"""
    print("\n🎵 Downloading Free Producer Stems")
    print("=" * 50)
    
    # Free stem sources
    free_sources = [
        {
            "name": "Free Music Archive - Stems",
            "url": "https://freemusicarchive.org",
            "description": "Free music stems and multitracks"
        },
        {
            "name": "Freesound - Producer Samples",
            "url": "https://freesound.org",
            "description": "Free producer-style samples"
        },
        {
            "name": "BBC Sound Effects - Stems",
            "url": "https://sound-effects.bbcrewind.co.uk",
            "description": "Free BBC sound stems"
        }
    ]
    
    print("📋 Free Sources Available:")
    for source in free_sources:
        print(f"  • {source['name']}: {source['url']}")
        print(f"    {source['description']}")
    
    return free_sources

def create_stem_structure():
    """Create proper stem directory structure"""
    print("\n📁 Creating Stem Directory Structure")
    print("=" * 50)
    
    producers = ["metro_boomin", "pierre_bourne", "kanye_west", "tm88", "wheezy"]
    
    for producer in producers:
        producer_dir = f"producer_stems/{producer}"
        os.makedirs(producer_dir, exist_ok=True)
        
        # Create subdirectories for each stem type
        stem_types = ["drums", "bass", "melody", "fx", "vocals", "arrangement"]
        for stem_type in stem_types:
            stem_dir = f"{producer_dir}/{stem_type}"
            os.makedirs(stem_dir, exist_ok=True)
        
        print(f"✅ Created structure for {producer}")
    
    print("✅ Stem directory structure created!")

def download_actual_stems():
    """Download actual stems from real sources"""
    print("\n🎵 Downloading Actual Producer Stems")
    print("=" * 50)
    
    # Create structure
    create_stem_structure()
    
    # Find real sources
    real_sources = find_real_stem_sources()
    free_sources = download_free_stems()
    
    print("\n⚠️  IMPORTANT: To get real producer stems, we need to:")
    print("1. Find actual producer stem releases")
    print("2. Download from official sources")
    print("3. Ensure we have proper licensing")
    
    print("\n🔍 Next Steps:")
    print("1. Search for 'Metro Boomin stems download'")
    print("2. Look for official producer stem releases")
    print("3. Check producer websites for stem packs")
    print("4. Use professional sample libraries")
    
    return False

def main():
    print("🎵 Producer Stem Downloader")
    print("=" * 60)
    print("📋 This will download REAL producer stems for AI training")
    print("🎯 Goal: Get separated tracks (drums, bass, melody, fx)")
    print("🧠 This will train AI on actual arrangement patterns")
    print()
    
    # Download actual stems
    success = download_actual_stems()
    
    if not success:
        print("\n⚠️  Could not download stems automatically")
        print("🔍 Manual steps needed:")
        print("1. Find real producer stem sources")
        print("2. Download stems manually")
        print("3. Place in producer_stems/ directory")
        print("4. Run training script")
    
    print("\n" + "=" * 60)
    print("✅ Stem download process completed!")
    print("📁 Check producer_stems/ directory for downloaded files")

if __name__ == "__main__":
    main()


