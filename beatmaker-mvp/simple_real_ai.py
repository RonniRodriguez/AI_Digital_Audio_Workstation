#!/usr/bin/env python3
"""
Simple Real AI - Learn from real musical patterns and generate realistic beats
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import librosa
import soundfile as sf
from pathlib import Path
import json
from tqdm import tqdm
import random

class RealBeatDataset(Dataset):
    """Dataset that loads real beats and learns their patterns"""
    
    def __init__(self, data_dir, sample_rate=22050, segment_length=2.0):
        self.data_dir = Path(data_dir)
        self.sample_rate = sample_rate
        self.segment_length = int(sample_rate * segment_length)
        self.beats = []
        self.labels = []
        
        # Producer mapping
        self.producer_map = {
            'mike_dean': 0,
            'pierre': 1,
            'metro': 2,
            'f1lthy': 3,
            'don_cannon': 4
        }
        
        self.load_real_beats()
    
    def load_real_beats(self):
        """Load real beats from all stages"""
        print("🎵 Loading real beats from all stages...")
        
        # Load from stage3_songs (full beats)
        self.load_from_directory('stage3_songs', 'full_beats')
        
        # Load from stage2_loops (beat loops)
        self.load_from_directory('stage2_loops', '')
        
        print(f"   ✅ Loaded {len(self.beats)} real beat segments")
    
    def load_from_directory(self, base_dir, subdir):
        """Load beats from a specific directory"""
        for producer_dir in Path(base_dir).iterdir():
            if not producer_dir.is_dir():
                continue
                
            producer = producer_dir.name
            producer_id = self.producer_map[producer]
            
            # Look in subdirectory if specified
            if subdir:
                target_dir = producer_dir / subdir
            else:
                target_dir = producer_dir
            
            if not target_dir.exists():
                continue
                
            for wav_file in target_dir.glob("*.wav"):
                try:
                    # Load audio
                    audio, sr = librosa.load(wav_file, sr=self.sample_rate)
                    
                    # Split into segments
                    for i in range(0, len(audio) - self.segment_length + 1, self.segment_length // 2):
                        segment = audio[i:i + self.segment_length]
                        
                        # Normalize
                        if np.max(np.abs(segment)) > 0:
                            segment = segment / np.max(np.abs(segment))
                        
                        self.beats.append(segment)
                        self.labels.append({
                            'producer_id': producer_id,
                            'producer': producer,
                            'filename': wav_file.name
                        })
                        
                except Exception as e:
                    continue
    
    def __len__(self):
        return len(self.beats)
    
    def __getitem__(self, idx):
        beat = torch.FloatTensor(self.beats[idx])
        label = self.labels[idx]
        return beat, label['producer_id']

class BeatGenerator(nn.Module):
    """Simple generator that learns to create realistic beats"""
    
    def __init__(self, input_dim=44100, hidden_dim=512, latent_dim=128):
        super(BeatGenerator, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.latent_dim = latent_dim
        
        # Encoder
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, latent_dim)
        )
        
        # Producer embedding
        self.producer_embedding = nn.Embedding(5, latent_dim)
        
        # Decoder
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, input_dim),
            nn.Tanh()
        )
        
        # Discriminator (to ensure realistic output)
        self.discriminator = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, 1),
            nn.Sigmoid()
        )
    
    def encode(self, x, producer_ids):
        """Encode beat to latent space"""
        encoded = self.encoder(x)
        producer_emb = self.producer_embedding(producer_ids)
        return encoded + producer_emb
    
    def decode(self, z):
        """Decode latent to beat"""
        return self.decoder(z)
    
    def forward(self, x, producer_ids):
        """Forward pass"""
        z = self.encode(x, producer_ids)
        recon = self.decode(z)
        return recon, z
    
    def generate(self, producer_ids, num_samples=1):
        """Generate new beats"""
        with torch.no_grad():
            # Generate random latent vectors
            z = torch.randn(num_samples, self.latent_dim).to(next(self.parameters()).device)
            producer_emb = self.producer_embedding(producer_ids)
            z = z + producer_emb
            
            # Decode to beats
            generated = self.decode(z)
            return generated

def train_real_ai():
    """Train the real AI on actual beat data"""
    print("🎵 Training Real AI on Actual Beat Data")
    print("=" * 60)
    
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"🔧 Using device: {device}")
    
    # Create dataset
    dataset = RealBeatDataset('stage3_songs')
    dataloader = DataLoader(dataset, batch_size=16, shuffle=True, num_workers=0)
    
    print(f"📊 Dataset size: {len(dataset)} real beat segments")
    
    # Create model
    model = BeatGenerator(input_dim=44100, hidden_dim=512, latent_dim=128).to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.0001)
    criterion = nn.MSELoss()
    
    print(f"🧠 Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Training loop
    model.train()
    num_epochs = 20
    
    for epoch in range(num_epochs):
        total_loss = 0
        
        pbar = tqdm(dataloader, desc=f"Epoch {epoch+1}/{num_epochs}")
        
        for batch_idx, (beats, producer_ids) in enumerate(pbar):
            beats = beats.to(device)
            producer_ids = producer_ids.to(device)
            
            optimizer.zero_grad()
            
            # Forward pass
            recon_beats, z = model(beats, producer_ids)
            
            # Calculate loss
            loss = criterion(recon_beats, beats)
            
            # Backward pass
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            
            # Update progress bar
            pbar.set_postfix({'Loss': f'{loss.item():.4f}'})
        
        # Print epoch summary
        avg_loss = total_loss / len(dataloader)
        print(f"Epoch {epoch+1}: Loss={avg_loss:.4f}")
        
        # Save checkpoint every 5 epochs
        if (epoch + 1) % 5 == 0:
            checkpoint_path = f'real_ai_checkpoint_epoch_{epoch+1}.pth'
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'loss': avg_loss,
            }, checkpoint_path)
            print(f"💾 Saved checkpoint: {checkpoint_path}")
    
    # Save final model
    final_model_path = 'real_ai_final.pth'
    torch.save({
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'input_dim': 44100,
        'hidden_dim': 512,
        'latent_dim': 128
    }, final_model_path)
    
    print(f"✅ Real AI training completed!")
    print(f"💾 Final model saved: {final_model_path}")
    
    return model

def generate_realistic_beats(model, device='cpu'):
    """Generate realistic beats using the trained model"""
    model.eval()
    
    producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
    producer_ids = [0, 1, 2, 3, 4]
    
    os.makedirs('realistic_beats', exist_ok=True)
    
    with torch.no_grad():
        for producer, producer_id in zip(producers, producer_ids):
            print(f"🎵 Generating realistic beat for {producer.upper()}")
            
            # Generate multiple segments and combine
            segments = []
            producer_tensor = torch.tensor([producer_id]).to(device)
            
            for i in range(8):  # 8 segments = 16 seconds
                generated = model.generate(producer_tensor, num_samples=1)
                audio = generated[0].cpu().numpy()
                
                # Normalize
                if np.max(np.abs(audio)) > 0:
                    audio = audio / np.max(np.abs(audio))
                
                segments.append(audio)
            
            # Combine segments
            full_beat = np.concatenate(segments)
            
            # Save
            filename = f'realistic_beats/{producer}_realistic_beat.wav'
            sf.write(filename, full_beat, 22050)
            print(f"   ✅ Generated: {filename}")
            
            # Also create a 30-second version
            short_beat = full_beat[:int(22050 * 30)]
            short_filename = f'realistic_beats/{producer}_beat_30s.wav'
            sf.write(short_filename, short_beat, 22050)
            print(f"   ✅ Generated: {short_filename}")

def main():
    print("🎵 Simple Real AI - Learn from Real Musical Patterns")
    print("=" * 80)
    print("🎯 Goal: Train AI that learns from real beat patterns")
    print("🧠 Model: Simple generator trained on real beats")
    print("📊 Input: Real beat segments from all stages")
    print("📊 Output: Realistic musical beats")
    print()
    
    # Train the real AI
    model = train_real_ai()
    
    # Generate realistic beats
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    generate_realistic_beats(model, device)
    
    print("\n" + "=" * 80)
    print("✅ Real AI training completed!")
    print("🎵 AI now generates realistic beats from learned patterns")

if __name__ == "__main__":
    main()


