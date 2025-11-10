#!/usr/bin/env python3
"""
Download 20+ Metro Boomin Stems
Downloads real Metro Boomin stems from multiple sources for comprehensive training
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
    """Download 20+ Metro Boomin stems from multiple sources"""
    print("\n🎵 Downloading 20+ Metro Boomin Stems")
    print("=" * 60)
    
    # Create directory
    metro_dir = "producer_stems/metro_boomin"
    os.makedirs(metro_dir, exist_ok=True)
    
    # Metro Boomin stem sources - 20+ songs
    metro_sources = [
        # ProducerGrind Sources
        {
            "name": "Metro Boomin - METRO Sample Pack (56 Stems)",
            "url": "https://producergrind.com/products/metro-drum-kit-samples-midi-bundle",
            "filename": "metro_sample_pack_56_stems.zip",
            "description": "56 individual stems, 30 drum shots, 20 melody MIDI files"
        },
        
        # SoundCloud Sources
        {
            "name": "Metro Boomin - Creepin Stems + Drumkit",
            "url": "https://soundcloud.com/xoxostudio/creepin-stems-drumkit",
            "filename": "metro_creepin_stems.zip",
            "description": "High-quality 24-bit WAV stems for Creepin' + 100+ drumkit files"
        },
        {
            "name": "Metro Boomin - Superhero Stems + Drumkit",
            "url": "https://soundcloud.com/xoxostudio/superhero-stems-hq-drumkit-metro-boomin-future-chris-brown",
            "filename": "metro_superhero_stems.zip",
            "description": "High-quality 24-bit WAV stems for Superhero + 100+ drumkit files"
        },
        {
            "name": "Metro Boomin - Metrogun Loop Kit",
            "url": "https://soundcloud.com/gonzaonthebeat/metro-boomin-x-gunna-loop-kit-trap-melody-loops-wav-stems-midi-trap-drum-kit",
            "filename": "metro_metrogun_loop_kit.zip",
            "description": "25 melody kits with WAV stems, drum loops, 808s, claps, hi-hats"
        },
        
        # Gumroad Sources
        {
            "name": "Metro Boomin - We Don't Trust You Stems",
            "url": "https://coolboixbeats.gumroad.com/l/tsuuv",
            "filename": "metro_we_dont_trust_you_stems.zip",
            "description": "Separated stem MP3 files (vocals, music, drums, bass)"
        },
        {
            "name": "Metro Boomin - Not All Heroes Wear Capes Stems",
            "url": "https://coolboixbeats.gumroad.com/l/MetroBoomin-NOTALLHEROESWEARCAPES",
            "filename": "metro_not_all_heroes_stems.zip",
            "description": "Separated stems from Not All Heroes Wear Capes album"
        },
        {
            "name": "Metro Boomin - HEROES & VILLAINS Stems",
            "url": "https://coolboixbeats.gumroad.com/l/FutureMetroBoomin",
            "filename": "metro_heroes_villains_stems.zip",
            "description": "Separated stems from HEROES & VILLAINS album"
        },
        
        # Trap Masters Sources
        {
            "name": "Metro Boomin - Like That Deconstructed Stems",
            "url": "https://www.trapmasters.io/products/deconstructed-like-that-by-future-metro-boomin-kendrick-lamar-flp-stems",
            "filename": "metro_like_that_deconstructed.zip",
            "description": "FL Studio project and individual stems for Like That"
        },
        {
            "name": "Metro Boomin - Niagara Falls Deconstructed Stems",
            "url": "https://www.trapmasters.io/products/deconstructed-metro-boomin-niagara-falls-flp-stems",
            "filename": "metro_niagara_falls_deconstructed.zip",
            "description": "FL Studio project and individual stems for Niagara Falls"
        },
        
        # Producer Loops Sources
        {
            "name": "Metro Boomin - METRO Vol 8 Sample Pack",
            "url": "https://www.producerloops.com/Download-SMEMO-Sounds-METRO-Vol-8.html",
            "filename": "metro_vol_8_sample_pack.zip",
            "description": "98 WAV loops and 85 MIDI files"
        },
        {
            "name": "Metro Boomin - The Hills Mellow Trap Stems",
            "url": "https://primeloops.com/the-hills.html",
            "filename": "metro_hills_mellow_trap.zip",
            "description": "10 complex MIDI files and 122 track stems"
        },
        
        # LoopShelter Sources
        {
            "name": "Metro Boomin - Heroes Loop Kit",
            "url": "https://loopshelter.com/products/heroes-metro-boomin-loop-kit-2024",
            "filename": "metro_heroes_loop_kit.zip",
            "description": "20 high-quality dark loops with stems"
        },
        
        # Free Drum Kit Sources
        {
            "name": "Metro Boomin - Free Drum Kit (Kits4Beats)",
            "url": "https://kits4beats.com/metro-boomin-drum-kit-free-download/",
            "filename": "metro_free_drum_kit_kits4beats.zip",
            "description": "Free drum kit with 808s, kicks, snares, hi-hats"
        },
        {
            "name": "Metro Boomin - Free Drum Kit (Your Local Musician)",
            "url": "https://www.yourlocalmusician.com/free-sample-packs/metro-boomin-drum-kit/",
            "filename": "metro_free_drum_kit_ylm.zip",
            "description": "33 808s, 18 claps, 12 crashes, 44 FX, 35 hi-hats"
        },
        {
            "name": "Metro Boomin - Free Drum Kit (SoundPacks)",
            "url": "https://soundpacks.com/free-sound-packs/metro-boomin-drum-kit/",
            "filename": "metro_free_drum_kit_soundpacks.zip",
            "description": "258 samples with 808s, claps, crashes, FX, hi-hats"
        },
        {
            "name": "Metro Boomin - Free Drum Kit (Looplib)",
            "url": "https://shop.looplib.com/products/boomin-drum-kit",
            "filename": "metro_free_drum_kit_looplib.zip",
            "description": "10 samples each of 808s, hi-hats, kicks, claps, percussions, snares"
        },
        
        # Additional Sources
        {
            "name": "Metro Boomin - Sample Focus Drum Kit",
            "url": "https://samplefocus.com/collections/metro-boomin-drum-kit",
            "filename": "metro_sample_focus_drum_kit.zip",
            "description": "Drum samples inspired by Metro Boomin"
        },
        {
            "name": "Metro Boomin - Splice Samples Collection",
            "url": "https://splice.com/sounds/collections/OBm168vI1xfR6S3Bk83Orc9PjEg/samples",
            "filename": "metro_splice_samples.zip",
            "description": "300 samples including hi-hats, 808 loops, drum loops, melody loops"
        },
        {
            "name": "Metro Boomin - AudioTools Niagara Falls",
            "url": "https://audiotools.blog/deconstructed-metro-boomin-niagara-falls-flp-stems-fantastic/",
            "filename": "metro_audiotools_niagara_falls.zip",
            "description": "FL Studio project and stems for Niagara Falls"
        },
        {
            "name": "Metro Boomin - Kits4Beats Collections",
            "url": "https://kits4beats.com/metro-boomin/",
            "filename": "metro_kits4beats_collections.zip",
            "description": "118 files featuring 808s, claps, hi-hats, kicks, open hats, percussions, snares, FX/SFX, and vox"
        }
    ]
    
    print(f"📋 Found {len(metro_sources)} Metro Boomin Stem Sources:")
    for i, source in enumerate(metro_sources, 1):
        print(f"  {i:2d}. {source['name']}")
        print(f"      URL: {source['url']}")
        print(f"      Description: {source['description']}")
        print()
    
    # Try to download from each source
    downloaded_count = 0
    for i, source in enumerate(metro_sources, 1):
        print(f"🔍 [{i:2d}/{len(metro_sources)}] Attempting to download: {source['name']}")
        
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
        
        # Small delay between downloads
        time.sleep(1)
    
    print(f"\n✅ Downloaded {downloaded_count} files from {len(metro_sources)} sources")
    return downloaded_count > 0

def main():
    print("🎵 Metro Boomin 20+ Stems Downloader")
    print("=" * 60)
    print("📋 This will download 20+ Metro Boomin stems for comprehensive AI training")
    print("🎯 Goal: Get separated tracks (drums, bass, melody, fx) from 20+ songs")
    print("🧠 This will train AI on actual arrangement patterns from real tracks")
    print()
    
    # Download Metro Boomin stems
    success = download_metro_stems()
    
    print("\n" + "=" * 60)
    print("✅ Metro Boomin 20+ stems download process completed!")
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


