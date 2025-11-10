#!/usr/bin/env python3
"""
Integrate NSynth samples with producer-specific datasets
"""

import os
import shutil
from tqdm import tqdm

def copy_samples(source_dir, target_dir, max_files=20):
    """Copy sample files from source to target"""
    if not os.path.exists(source_dir):
        return 0
    
    os.makedirs(target_dir, exist_ok=True)
    
    files = [f for f in os.listdir(source_dir) if f.endswith('.wav')][:max_files]
    copied = 0
    
    for file in files:
        src = os.path.join(source_dir, file)
        dst = os.path.join(target_dir, file)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
            copied += 1
    
    return copied

def integrate_nsynth_samples():
    """Copy NSynth samples to producer folders"""
    print("🎵 Integrating NSynth samples with producer datasets...")
    print("=" * 60)
    
    nsynth_base = "real_dataset_complete/producers"
    target_base = "real_producer_dataset"
    
    # Producer-specific mappings
    mappings = {
        "metro": {
            "synths": ("synths", 30),      # Dark synths
            "keys": ("keys", 20),           # Piano/keys
            "strings": ("strings", 25),     # Orchestral strings
            "brass": ("brass", 10),         # Brass hits
            "bass": ("808s", 15),           # Sub bass as 808s
            "fx": ("fx", 20)                # Atmospheric FX
        },
        "pierre": {
            "synths": ("synths", 40),      # Bright synths
            "keys": ("keys", 30),           # Video game sounds
            "strings": ("loops", 10),       # Melodic elements
            "bass": ("bass", 10)
        },
        "kanye": {
            "keys": ("keys", 30),           # Gospel keys
            "strings": ("strings", 30),     # Orchestral
            "brass": ("brass", 20),         # Soul brass
            "synths": ("synths", 15)
        },
        "tm88": {
            "synths": ("synths", 25),      # Dark synths
            "fx": ("fx", 30),              # Horror FX
            "strings": ("strings", 15),     # Cinematic strings
            "bass": ("808s", 10)
        },
        "wheezy": {
            "keys": ("keys", 20),           # Melodic keys
            "synths": ("synths", 25),       # Modern synths
            "strings": ("loops", 15),       # Guitar-like sounds
            "bass": ("bass", 10)
        },
        "southside": {
            "brass": ("brass", 25),         # Aggressive brass
            "synths": ("synths", 20),       # Hard synths
            "bass": ("808s", 20),           # Heavy 808s
            "fx": ("fx", 10)
        },
        "murda": {
            "keys": ("keys", 25),           # Dark pianos
            "strings": ("strings", 30),     # Cinematic strings
            "synths": ("synths", 15),       # Atmospheric
            "fx": ("fx", 15)
        },
        "tay_keith": {
            "synths": ("synths", 30),       # Memphis synths
            "bass": ("808s", 20),           # Memphis 808s
            "brass": ("brass", 10)
        },
        "opium": {
            "synths": ("synths", 40),       # Hyperpop synths
            "fx": ("fx", 25),               # Distorted FX
            "bass": ("bass", 15)
        },
        "mike_dean": {
            "synths": ("synths", 30),       # Vintage synths
            "keys": ("keys", 25),           # Electric pianos
            "strings": ("loops", 20),       # Guitar-like
            "fx": ("fx", 15)                # Psychedelic FX
        }
    }
    
    total_copied = 0
    
    for producer, categories in mappings.items():
        print(f"\n📁 {producer.upper()}:")
        producer_copied = 0
        
        for nsynth_cat, (target_cat, max_files) in categories.items():
            source = os.path.join(nsynth_base, producer, nsynth_cat)
            target = os.path.join(target_base, producer, target_cat)
            
            copied = copy_samples(source, target, max_files)
            if copied > 0:
                print(f"  ✅ {nsynth_cat} → {target_cat}: {copied} samples")
                producer_copied += copied
        
        if producer_copied > 0:
            print(f"  Total: {producer_copied} samples")
            total_copied += producer_copied
    
    print(f"\n🎉 Total samples integrated: {total_copied}")
    return total_copied

def create_sample_metadata():
    """Create metadata for the integrated dataset"""
    print("\n📝 Creating sample metadata...")
    
    import json
    
    dataset_dir = "real_producer_dataset"
    metadata = {}
    
    for producer in os.listdir(dataset_dir):
        producer_dir = os.path.join(dataset_dir, producer)
        if not os.path.isdir(producer_dir):
            continue
        
        producer_data = {}
        total_samples = 0
        
        for category in os.listdir(producer_dir):
            category_dir = os.path.join(producer_dir, category)
            if not os.path.isdir(category_dir):
                continue
            
            samples = [f for f in os.listdir(category_dir) if f.endswith('.wav')]
            producer_data[category] = len(samples)
            total_samples += len(samples)
        
        metadata[producer] = {
            "categories": producer_data,
            "total": total_samples
        }
    
    # Save metadata
    with open(os.path.join(dataset_dir, "sample_counts.json"), "w") as f:
        json.dump(metadata, f, indent=2)
    
    # Print summary
    print("\n📊 Dataset Summary:")
    for producer, data in metadata.items():
        if data["total"] > 0:
            print(f"  {producer.upper()}: {data['total']} samples")
            for cat, count in data["categories"].items():
                if count > 0:
                    print(f"    - {cat}: {count}")
    
    return metadata

def main():
    print("🚀 Dataset Integration Tool")
    print("=" * 60)
    
    # Check if NSynth exists
    if not os.path.exists("real_dataset_complete/producers"):
        print("❌ NSynth dataset not found at real_dataset_complete/producers")
        print("   Please ensure the NSynth dataset is downloaded first")
        return
    
    # Integrate samples
    total = integrate_nsynth_samples()
    
    if total > 0:
        # Create metadata
        metadata = create_sample_metadata()
        
        print("\n" + "=" * 60)
        print("✅ Integration Complete!")
        print(f"📁 Dataset location: real_producer_dataset/")
        print(f"🎵 Total samples integrated: {total}")
        print("\n💡 Next steps:")
        print("1. Download drum kits from the URLs provided")
        print("2. Add them to the drums/808s folders")
        print("3. Train the AI with this real dataset")
    else:
        print("⚠️ No samples were copied")

if __name__ == "__main__":
    main()


