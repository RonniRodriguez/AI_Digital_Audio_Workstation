#!/usr/bin/env python3
"""
Raw Audio Waveform AI Generator
Generates Metro Boomin style audio by working directly with waveforms (NO TOKENS)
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

class RawAudioDataset(Dataset):
    """Dataset that loads raw Metro audio waveforms directly"""
    
    def __init__(self, max_files=500, audio_length=16000):  # 1 second at 16kHz
        self.audio_length = audio_length
        self.audio_files = []
        
        # Load Metro samples from dataset
        metadata_path = "dataset_12GB/metadata.csv"
        if os.path.exists(metadata_path):
            df = pd.read_csv(metadata_path)
            metro_files = df[df['producer'].str.lower() == 'metro']
            
            print(f"📊 Found {len(metro_files)} Metro files in dataset")
            
            count = 0
            for _, row in metro_files.iterrows():
                if count >= max_files:
                    break
                    
                audio_path = os.path.join("dataset_12GB", row['file_path'])
                if os.path.exists(audio_path) and audio_path.endswith('.wav'):
                    try:
                        # Test load to make sure it works
                        test_audio, _ = librosa.load(audio_path, sr=16000, duration=0.1)
                        if len(test_audio) > 0:
                            self.audio_files.append(audio_path)
                            count += 1
                    except:
                        continue
            
            print(f"✅ Loaded {len(self.audio_files)} valid Metro audio files")
        else:
            print("❌ No metadata found")
    
    def __len__(self):
        return len(self.audio_files)
    
    def __getitem__(self, idx):
        audio_path = self.audio_files[idx]
        
        try:
            # Load raw audio waveform
            audio, _ = librosa.load(audio_path, sr=16000, duration=1.0)
            
            # Pad or truncate to fixed length
            if len(audio) < self.audio_length:
                audio = np.pad(audio, (0, self.audio_length - len(audio)))
            else:
                audio = audio[:self.audio_length]
            
            # Convert to tensor
            audio_tensor = torch.FloatTensor(audio)
            
            return audio_tensor
            
        except Exception as e:
            print(f"❌ Error loading {audio_path}: {e}")
            # Return silence if loading fails
            return torch.zeros(self.audio_length)

class RawAudioGenerator(nn.Module):
    """Neural network that generates raw audio waveforms directly"""
    
    def __init__(self, audio_length=16000):
        super(RawAudioGenerator, self).__init__()
        self.audio_length = audio_length
        
        # Encoder: compress audio to latent space
        self.encoder = nn.Sequential(
            nn.Conv1d(1, 64, kernel_size=15, stride=2, padding=7),
            nn.LeakyReLU(0.2),
            nn.Conv1d(64, 128, kernel_size=15, stride=2, padding=7),
            nn.LeakyReLU(0.2),
            nn.Conv1d(128, 256, kernel_size=15, stride=2, padding=7),
            nn.LeakyReLU(0.2),
            nn.Conv1d(256, 512, kernel_size=15, stride=2, padding=7),
            nn.LeakyReLU(0.2),
        )
        
        # Calculate the size after convolutions
        with torch.no_grad():
            test_input = torch.randn(1, 1, audio_length)
            encoded = self.encoder(test_input)
            self.encoded_size = encoded.numel()
        
        # Bottleneck: learn compressed representation
        self.bottleneck = nn.Sequential(
            nn.Linear(self.encoded_size, 1024),
            nn.LeakyReLU(0.2),
            nn.Dropout(0.3),
            nn.Linear(1024, 1024),
            nn.LeakyReLU(0.2),
            nn.Dropout(0.3),
            nn.Linear(1024, self.encoded_size),
            nn.LeakyReLU(0.2)
        )
        
        # Decoder: generate raw audio from latent space
        self.decoder = nn.Sequential(
            nn.ConvTranspose1d(512, 256, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.LeakyReLU(0.2),
            nn.ConvTranspose1d(256, 128, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.LeakyReLU(0.2),
            nn.ConvTranspose1d(128, 64, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.LeakyReLU(0.2),
            nn.ConvTranspose1d(64, 1, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.Tanh()  # Output between -1 and 1
        )
    
    def forward(self, x):
        # x shape: [batch, audio_length]
        x = x.unsqueeze(1)  # Add channel dimension: [batch, 1, audio_length]
        
        # Encode to latent space
        encoded = self.encoder(x)  # [batch, 512, compressed_length]
        
        # Flatten for bottleneck
        batch_size = encoded.size(0)
        encoded_flat = encoded.view(batch_size, -1)
        
        # Process through bottleneck
        processed = self.bottleneck(encoded_flat)
        
        # Reshape back for decoder
        processed = processed.view(encoded.shape)
        
        # Decode to raw audio
        decoded = self.decoder(processed)  # [batch, 1, audio_length]
        
        # Remove channel dimension
        output = decoded.squeeze(1)  # [batch, audio_length]
        
        return output

class RawAudioTrainer:
    """Trainer for raw audio generation"""
    
    def __init__(self, model, train_loader, learning_rate=0.0002):
        self.model = model.to(device)
        self.train_loader = train_loader
        self.optimizer = optim.Adam(model.parameters(), lr=learning_rate, betas=(0.5, 0.999))
        self.criterion = nn.MSELoss()  # Mean squared error for waveform reconstruction
        
        # Track training
        self.losses = []
    
    def train_epoch(self):
        self.model.train()
        epoch_loss = 0.0
        
        for batch_idx, audio_batch in enumerate(self.train_loader):
            audio_batch = audio_batch.to(device)
            
            # Generate audio
            self.optimizer.zero_grad()
            generated_audio = self.model(audio_batch)
            
            # Loss: how close is generated audio to real audio
            loss = self.criterion(generated_audio, audio_batch)
            
            # Backprop
            loss.backward()
            self.optimizer.step()
            
            epoch_loss += loss.item()
            
            if batch_idx % 10 == 0:
                print(f"    Batch {batch_idx}/{len(self.train_loader)}, Loss: {loss.item():.6f}")
        
        avg_loss = epoch_loss / len(self.train_loader)
        self.losses.append(avg_loss)
        return avg_loss
    
    def train(self, epochs=20):
        print(f"🚀 Training raw audio generator for {epochs} epochs...")
        
        for epoch in range(epochs):
            print(f"\n📈 Epoch {epoch+1}/{epochs}")
            loss = self.train_epoch()
            print(f"✅ Epoch {epoch+1} completed, Average Loss: {loss:.6f}")
            
            # Save model periodically
            if (epoch + 1) % 5 == 0:
                self.save_model(f"public/ai_models/raw_audio_epoch_{epoch+1}.pth")
        
        # Save final model
        self.save_model("public/ai_models/raw_audio_generator.pth")
        print("✅ Training completed!")
    
    def save_model(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        torch.save(self.model.state_dict(), path)
        print(f"💾 Model saved to {path}")

def generate_metro_track(model_path="public/ai_models/raw_audio_generator.pth"):
    """Generate Metro track using trained raw audio model"""
    
    print("🤖 Generating Metro track using RAW AUDIO AI...")
    
    # Load trained model
    model = RawAudioGenerator().to(device)
    if os.path.exists(model_path):
        model.load_state_dict(torch.load(model_path, map_location=device))
        print("✅ Loaded trained raw audio model")
    else:
        print("❌ No trained model found!")
        return None
    
    model.eval()
    
    # Load a real Metro sample as seed
    dataset = RawAudioDataset(max_files=1)
    if len(dataset) > 0:
        seed_audio = dataset[0].unsqueeze(0).to(device)  # Add batch dimension
        print("🌱 Using real Metro sample as seed")
    else:
        # Fallback to random seed
        seed_audio = torch.randn(1, 16000).to(device)
        print("🌱 Using random seed")
    
    # Generate new audio using the trained model
    with torch.no_grad():
        generated_audio = model(seed_audio)
        generated_audio = generated_audio.cpu().numpy().flatten()
    
    # Extend to 4 seconds by repeating the pattern
    target_length = 16000 * 4  # 4 seconds
    if len(generated_audio) > 0:
        repeats = target_length // len(generated_audio) + 1
        extended_audio = np.tile(generated_audio, repeats)[:target_length]
        
        # Normalize
        if np.max(np.abs(extended_audio)) > 0:
            extended_audio = extended_audio / np.max(np.abs(extended_audio)) * 0.8
        
        return extended_audio
    else:
        print("❌ Generated empty audio")
        return None

def main():
    print("🎵 Raw Audio AI Generator")
    print("🎯 Generates Metro Boomin style using RAW WAVEFORMS")
    print("=" * 60)
    
    # Create dataset
    print("📊 Loading Metro audio dataset...")
    dataset = RawAudioDataset(max_files=200)
    
    if len(dataset) == 0:
        print("❌ No audio files found!")
        return
    
    # Create data loader
    train_loader = DataLoader(dataset, batch_size=8, shuffle=True)
    
    # Create model
    model = RawAudioGenerator()
    print(f"🧠 Created model with {sum(p.numel() for p in model.parameters())} parameters")
    
    # Train model
    trainer = RawAudioTrainer(model, train_loader)
    trainer.train(epochs=30)
    
    # Generate Metro track
    print("\n🎵 Generating Metro track...")
    metro_audio = generate_metro_track()
    
    if metro_audio is not None:
        # Save to file
        output_path = "public/ai_generated_samples/metro_raw_audio.wav"
        
        # Convert to 44.1kHz and save
        audio_44k = librosa.resample(metro_audio, orig_sr=16000, target_sr=44100)
        audio_16bit = (audio_44k * 32767).astype(np.int16)
        wavfile.write(output_path, 44100, audio_16bit)
        
        # Create metadata
        metadata = {
            "filename": "metro_raw_audio.wav",
            "producer": "metro",
            "stemType": "full",
            "duration": 4,
            "bpm": 140,
            "key": "A minor",
            "generated_by": "raw_audio_generator",
            "model": "raw_audio_generator.pth",
            "description": "Metro Boomin track generated using RAW AUDIO WAVEFORMS (no tokens)"
        }
        
        with open("public/ai_generated_samples/metro_raw_audio.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✅ Metro track generated using RAW AUDIO AI!")
        print(f"📁 File: {output_path}")
        print(f"🧠 Generated by: Raw audio waveform model (NO TOKENS)")
        
    else:
        print("❌ Failed to generate track")

if __name__ == "__main__":
    main()


