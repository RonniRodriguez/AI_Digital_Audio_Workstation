#!/usr/bin/env python3
"""
Simple Raw Audio AI Generator
Much smaller model appropriate for our dataset size
"""

import os
import pandas as pd
import numpy as np
import librosa
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import json
from scipy.io import wavfile
import warnings
warnings.filterwarnings('ignore')

# Set device
device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
print(f"🚀 Using device: {device}")

class SimpleRawAudioDataset(Dataset):
    """Simple dataset for raw Metro audio"""
    
    def __init__(self, max_files=1000, audio_length=4000):  # 0.25 seconds at 16kHz
        self.audio_length = audio_length
        self.audio_files = []
        
        # Load Metro samples
        metadata_path = "dataset_12GB/metadata.csv"
        if os.path.exists(metadata_path):
            df = pd.read_csv(metadata_path)
            metro_files = df[df['producer'].str.lower() == 'metro']
            
            count = 0
            for _, row in metro_files.iterrows():
                if count >= max_files:
                    break
                    
                audio_path = os.path.join("dataset_12GB", row['file_path'])
                if os.path.exists(audio_path) and audio_path.endswith('.wav'):
                    try:
                        test_audio, _ = librosa.load(audio_path, sr=16000, duration=0.1)
                        if len(test_audio) > 0:
                            self.audio_files.append(audio_path)
                            count += 1
                    except:
                        continue
            
            print(f"✅ Loaded {len(self.audio_files)} Metro audio files")
    
    def __len__(self):
        return len(self.audio_files)
    
    def __getitem__(self, idx):
        audio_path = self.audio_files[idx]
        
        try:
            # Load short audio clip
            audio, _ = librosa.load(audio_path, sr=16000, duration=0.25)
            
            # Pad or truncate
            if len(audio) < self.audio_length:
                audio = np.pad(audio, (0, self.audio_length - len(audio)))
            else:
                audio = audio[:self.audio_length]
            
            return torch.FloatTensor(audio)
            
        except:
            return torch.zeros(self.audio_length)

class SimpleRawAudioGenerator(nn.Module):
    """Very simple raw audio generator - appropriate for small dataset"""
    
    def __init__(self, audio_length=4000):
        super(SimpleRawAudioGenerator, self).__init__()
        self.audio_length = audio_length
        
        # MICRO architecture for 600 samples
        self.encoder = nn.Sequential(
            nn.Linear(audio_length, 32),
            nn.ReLU(),
            nn.Linear(32, 16),
            nn.ReLU()
        )
        
        self.decoder = nn.Sequential(
            nn.Linear(16, 32),
            nn.ReLU(),
            nn.Linear(32, audio_length),
            nn.Tanh()
        )
    
    def forward(self, x):
        # Encode
        encoded = self.encoder(x)
        # Decode
        decoded = self.decoder(encoded)
        return decoded

def count_parameters(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)

def main():
    print("🎵 Simple Raw Audio AI Generator")
    print("🎯 Small model for our dataset size")
    print("=" * 50)
    
    # Create dataset with ALL Metro samples
    dataset = SimpleRawAudioDataset(max_files=1000)  # Use all available Metro samples
    
    if len(dataset) == 0:
        print("❌ No audio files found!")
        return
    
    # Create model
    model = SimpleRawAudioGenerator()
    param_count = count_parameters(model)
    print(f"🧠 Model parameters: {param_count:,}")
    
    if param_count > 500000:  # 500K parameters max
        print("⚠️ Model still too large for dataset!")
        return
    
    # Create data loader
    train_loader = DataLoader(dataset, batch_size=4, shuffle=True)
    
    # Simple training
    model = model.to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.MSELoss()
    
    print(f"🚀 Training for 10 epochs...")
    
    for epoch in range(10):
        model.train()
        epoch_loss = 0.0
        
        for batch_idx, audio_batch in enumerate(train_loader):
            audio_batch = audio_batch.to(device)
            
            optimizer.zero_grad()
            generated = model(audio_batch)
            loss = criterion(generated, audio_batch)
            loss.backward()
            optimizer.step()
            
            epoch_loss += loss.item()
        
        avg_loss = epoch_loss / len(train_loader)
        print(f"Epoch {epoch+1}/10, Loss: {avg_loss:.6f}")
    
    # Save model
    os.makedirs("public/ai_models", exist_ok=True)
    torch.save(model.state_dict(), "public/ai_models/simple_raw_audio.pth")
    
    # Generate sample
    model.eval()
    with torch.no_grad():
        # Use first training sample as seed
        seed = dataset[0].unsqueeze(0).to(device)
        generated = model(seed)
        generated_audio = generated.cpu().numpy().flatten()
        
        # Extend to 2 seconds
        target_length = 16000 * 2
        repeats = target_length // len(generated_audio) + 1
        extended = np.tile(generated_audio, repeats)[:target_length]
        
        # Normalize
        if np.max(np.abs(extended)) > 0:
            extended = extended / np.max(np.abs(extended)) * 0.8
        
        # Save
        output_path = "public/ai_generated_samples/metro_simple_raw.wav"
        audio_44k = librosa.resample(extended, orig_sr=16000, target_sr=44100)
        audio_16bit = (audio_44k * 32767).astype(np.int16)
        wavfile.write(output_path, 44100, audio_16bit)
        
        # Metadata
        metadata = {
            "filename": "metro_simple_raw.wav",
            "producer": "metro",
            "stemType": "full",
            "duration": 2,
            "generated_by": "simple_raw_audio_generator",
            "parameters": param_count,
            "description": "Simple raw audio model - appropriate size for dataset"
        }
        
        with open("public/ai_generated_samples/metro_simple_raw.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✅ Generated Metro track with {param_count:,} parameters")
        print(f"📁 File: {output_path}")

if __name__ == "__main__":
    main()
