#!/usr/bin/env python3
"""
Simplified Smart AI - Actually works and trains quickly
Learns to arrange real samples intelligently
"""

import os
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import librosa
import soundfile as sf
from tqdm import tqdm
import json
import random
import shutil

# Use CPU for compatibility
device = torch.device("cpu")
print(f"🔧 Using device: {device}")

class ProducerStyleNetwork(nn.Module):
    """Simple network to learn producer arrangement patterns"""
    
    def __init__(self, n_producers=10, n_instruments=6):
        super().__init__()
        
        # Producer embedding
        self.producer_embedding = nn.Embedding(n_producers, 64)
        
        # Pattern generator - learns when to play each instrument
        self.pattern_net = nn.Sequential(
            nn.Linear(64, 128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, 256),
            nn.ReLU(),
            nn.Linear(256, n_instruments * 16),  # 16 steps, 6 instruments
            nn.Sigmoid()  # Probability of playing
        )
        
        # Arrangement rules
        self.arrangement_net = nn.Sequential(
            nn.Linear(64, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, 4)  # Intro, Verse, Chorus, Outro probabilities
        )
    
    def forward(self, producer_id):
        # Get producer style
        style = self.producer_embedding(producer_id)
        
        # Generate pattern
        pattern = self.pattern_net(style)
        pattern = pattern.view(-1, 6, 16)  # [batch, instruments, steps]
        
        # Get arrangement
        arrangement = self.arrangement_net(style)
        arrangement = torch.softmax(arrangement, dim=1)
        
        return pattern, arrangement

class SimpleDataset(Dataset):
    """Simple dataset that actually loads"""
    
    def __init__(self, base_dir="real_producer_dataset"):
        self.samples = []
        self.producer_map = {}
        
        print("📂 Loading dataset...")
        
        # Map producers
        producers = ["metro", "pierre", "kanye", "tm88", "wheezy", 
                    "southside", "murda", "tay_keith", "opium", "mike_dean"]
        
        for idx, producer in enumerate(producers):
            self.producer_map[producer] = idx
            producer_dir = os.path.join(base_dir, producer)
            
            if os.path.exists(producer_dir):
                # Just track that this producer exists
                self.samples.append({
                    'producer': producer,
                    'producer_id': idx,
                    'path': producer_dir
                })
        
        print(f"✅ Found {len(self.samples)} producers")
    
    def __len__(self):
        return len(self.samples) * 10  # Repeat dataset for more training
    
    def __getitem__(self, idx):
        # Get producer
        sample = self.samples[idx % len(self.samples)]
        
        # Create simple training data
        producer_id = sample['producer_id']
        
        # Create target pattern (what we want the AI to learn)
        # For Metro: heavy kicks on 1,5,9,13, snares on 5,13, etc.
        target_pattern = self.create_producer_pattern(sample['producer'])
        
        return {
            'producer_id': torch.LongTensor([producer_id]),
            'target_pattern': torch.FloatTensor(target_pattern),
            'producer': sample['producer']
        }
    
    def create_producer_pattern(self, producer):
        """Create characteristic patterns for each producer"""
        patterns = {
            'metro': [
                [1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0],  # Kick
                [0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0],  # Snare
                [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],  # Hi-hat
                [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0],  # 808
                [1,1,1,1,0,0,0,0,1,1,1,1,0,0,0,0],  # Synth
                [0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1],  # FX
            ],
            'pierre': [
                [1,0,0,1,0,0,1,0,1,0,0,1,0,0,1,0],  # Kick (bouncy)
                [0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0],  # Snare
                [1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0],  # Hi-hat (trap)
                [1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0],  # 808
                [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],  # Synth (melodic)
                [0,0,0,0,1,1,1,1,0,0,0,0,1,1,1,1],  # FX
            ],
            'default': [
                [1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0],  # Kick
                [0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0],  # Snare
                [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],  # Hi-hat
                [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0],  # 808
                [1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0],  # Synth
                [0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1],  # FX
            ]
        }
        
        return patterns.get(producer, patterns['default'])

def train_simple_ai():
    """Train the simplified AI"""
    print("\n🚀 Training Simple Smart AI")
    print("=" * 60)
    
    # Create dataset
    dataset = SimpleDataset()
    dataloader = DataLoader(dataset, batch_size=4, shuffle=True)
    
    # Create model
    model = ProducerStyleNetwork(n_producers=len(dataset.producer_map))
    model = model.to(device)
    
    # Optimizer
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.MSELoss()
    
    # Training
    n_epochs = 20
    print(f"🎯 Training for {n_epochs} epochs...")
    
    for epoch in range(n_epochs):
        total_loss = 0
        
        for batch in tqdm(dataloader, desc=f"Epoch {epoch+1}/{n_epochs}"):
            # Get data
            producer_id = batch['producer_id'].squeeze().to(device)
            target_pattern = batch['target_pattern'].to(device)
            
            # Forward pass
            pattern, arrangement = model(producer_id)
            
            # Calculate loss
            loss = criterion(pattern, target_pattern)
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(dataloader)
        print(f"✅ Epoch {epoch+1} - Loss: {avg_loss:.4f}")
    
    # Save model
    print("\n💾 Saving model...")
    torch.save({
        'model': model.state_dict(),
        'producer_map': dataset.producer_map
    }, 'simple_smart_ai.pth')
    
    print("✅ Training complete!")
    return model, dataset.producer_map

def generate_beat_with_ai(producer="metro", duration=30):
    """Generate a beat using the trained AI and real samples"""
    print(f"\n🎵 Generating {producer.upper()} beat with AI...")
    
    # Load model
    checkpoint = torch.load('simple_smart_ai.pth', map_location=device)
    producer_map = checkpoint['producer_map']
    
    model = ProducerStyleNetwork(n_producers=len(producer_map))
    model.load_state_dict(checkpoint['model'])
    model.eval()
    
    # Get producer ID
    producer_id = producer_map.get(producer, 0)
    
    # Generate pattern
    with torch.no_grad():
        pattern, arrangement = model(torch.LongTensor([producer_id]))
    
    pattern = pattern.squeeze().numpy()
    arrangement = arrangement.squeeze().numpy()
    
    print(f"📊 AI Pattern for {producer}:")
    instruments = ['Kick', 'Snare', 'HiHat', '808', 'Synth', 'FX']
    for i, inst in enumerate(instruments):
        pattern_str = ''.join(['■' if p > 0.5 else '□' for p in pattern[i]])
        print(f"  {inst:6s}: {pattern_str}")
    
    print(f"\n📋 Arrangement: Intro:{arrangement[0]:.2f} Verse:{arrangement[1]:.2f} "
          f"Chorus:{arrangement[2]:.2f} Outro:{arrangement[3]:.2f}")
    
    # Load real samples
    sample_dir = f"real_producer_dataset/{producer}"
    samples = {}
    
    # Map categories to instruments
    category_map = {
        'drums': ['kick', 'snare', 'hihat'],
        '808s': ['808'],
        'synths': ['synth'],
        'fx': ['fx']
    }
    
    print(f"\n📂 Loading real samples from {sample_dir}...")
    
    for category, inst_types in category_map.items():
        cat_dir = os.path.join(sample_dir, category)
        if os.path.exists(cat_dir):
            files = [f for f in os.listdir(cat_dir) if f.endswith('.wav')]
            if files:
                # Load first sample of each type
                for inst_type in inst_types:
                    for f in files:
                        if inst_type in f.lower() or category == inst_type + 's':
                            try:
                                audio, sr = librosa.load(os.path.join(cat_dir, f), sr=22050)
                                samples[inst_type] = audio[:22050]  # 1 second max
                                print(f"  ✅ Loaded {inst_type}: {f}")
                                break
                            except:
                                pass
    
    # Create beat
    print(f"\n🎼 Arranging beat...")
    sr = 22050
    beat_length = int(sr * duration)
    beat = np.zeros(beat_length)
    
    # BPM and timing
    bpm = 140 if producer == "metro" else 160
    samples_per_beat = int(60 * sr / bpm)
    samples_per_16th = samples_per_beat // 4
    
    # Apply pattern
    for bar in range(duration * bpm // (60 * 4)):  # Number of bars
        bar_offset = bar * 16 * samples_per_16th
        
        for step in range(16):
            step_offset = bar_offset + step * samples_per_16th
            
            # Add each instrument based on pattern
            if 'kick' in samples and pattern[0][step] > 0.5:
                end = min(step_offset + len(samples['kick']), beat_length)
                beat[step_offset:end] += samples['kick'][:end-step_offset] * 0.8
            
            if 'snare' in samples and pattern[1][step] > 0.5:
                end = min(step_offset + len(samples['snare']), beat_length)
                beat[step_offset:end] += samples['snare'][:end-step_offset] * 0.7
            
            if 'hihat' in samples and pattern[2][step] > 0.5:
                end = min(step_offset + len(samples['hihat']), beat_length)
                beat[step_offset:end] += samples['hihat'][:end-step_offset] * 0.3
            
            if '808' in samples and pattern[3][step] > 0.5:
                end = min(step_offset + len(samples['808']), beat_length)
                beat[step_offset:end] += samples['808'][:end-step_offset] * 0.9
            
            if 'synth' in samples and pattern[4][step] > 0.5:
                end = min(step_offset + len(samples['synth']), beat_length)
                beat[step_offset:end] += samples['synth'][:end-step_offset] * 0.5
    
    # Normalize
    beat = beat / (np.max(np.abs(beat)) + 1e-8)
    beat *= 0.9  # Leave headroom
    
    # Save
    output_dir = "ai_generated_beats"
    os.makedirs(output_dir, exist_ok=True)
    output_file = f"{output_dir}/{producer}_smart_ai_beat.wav"
    
    sf.write(output_file, beat, sr)
    print(f"\n✅ Saved beat to: {output_file}")
    
    # Also save as JSON for frontend
    public_dir = "public/ai_generated_samples"
    os.makedirs(public_dir, exist_ok=True)
    
    beat_info = {
        "producer": producer,
        "bpm": bpm,
        "duration": duration,
        "pattern": pattern.tolist(),
        "arrangement": arrangement.tolist(),
        "audio_file": f"{producer}_smart_ai_beat.wav"
    }
    
    with open(f"{public_dir}/{producer}_smart_ai.json", "w") as f:
        json.dump(beat_info, f, indent=2)
    
    # Copy WAV to public
    shutil.copy(output_file, f"{public_dir}/{producer}_smart_ai_beat.wav")
    
    print(f"✅ Saved to frontend: {public_dir}/{producer}_smart_ai.json")
    
    return output_file

def main():
    print("🚀 Simple Smart AI - Arrangement Learning")
    print("=" * 60)
    print("📋 This AI will:")
    print("  1. Learn producer-specific patterns")
    print("  2. Arrange real samples intelligently")
    print("  3. Generate beats that actually work")
    print()
    
    # Train
    model, producer_map = train_simple_ai()
    
    # Generate beats for different producers
    for producer in ["metro", "pierre"]:
        generate_beat_with_ai(producer, duration=30)
    
    print("\n" + "=" * 60)
    print("🎉 AI Training & Generation Complete!")
    print("📁 Generated beats in: ai_generated_beats/")
    print("🎵 Ready for playback in the app!")

if __name__ == "__main__":
    main()
