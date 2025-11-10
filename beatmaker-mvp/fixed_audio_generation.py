#!/usr/bin/env python3
"""
Fixed Audio Generation
Properly saves audio without corruption
"""

import os
import pandas as pd
import numpy as np
import librosa
import soundfile as sf
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import json
import warnings
warnings.filterwarnings('ignore')

# Set device
device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
print(f"🚀 Using device: {device}")

class CleanAudioDataset(Dataset):
    """Clean dataset that ensures valid audio"""
    
    def __init__(self, max_files=100, audio_length=8000):
        self.audio_length = audio_length
        self.audio_files = []
        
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
                        # Test load and validate
                        audio, sr = librosa.load(audio_path, sr=16000, duration=0.5)
                        
                        # Check for valid audio
                        if len(audio) > 1000 and not np.all(audio == 0) and np.isfinite(audio).all():
                            # Normalize to prevent clipping
                            if np.max(np.abs(audio)) > 0:
                                audio = audio / np.max(np.abs(audio)) * 0.8
                            
                            self.audio_files.append(audio_path)
                            count += 1
                            
                            if count <= 5:  # Show first few files
                                print(f"✅ Validated: {os.path.basename(audio_path)}")
                    except Exception as e:
                        continue
            
            print(f"✅ Loaded {len(self.audio_files)} clean Metro audio files")
    
    def __len__(self):
        return len(self.audio_files)
    
    def __getitem__(self, idx):
        audio_path = self.audio_files[idx]
        
        try:
            # Load and clean audio
            audio, _ = librosa.load(audio_path, sr=16000, duration=0.5)
            
            # Clean the audio
            audio = np.nan_to_num(audio, nan=0.0, posinf=0.0, neginf=0.0)
            
            # Normalize
            if np.max(np.abs(audio)) > 0:
                audio = audio / np.max(np.abs(audio)) * 0.8
            
            # Pad or truncate
            if len(audio) < self.audio_length:
                audio = np.pad(audio, (0, self.audio_length - len(audio)))
            else:
                audio = audio[:self.audio_length]
            
            return torch.FloatTensor(audio)
            
        except:
            # Return clean silence if loading fails
            return torch.zeros(self.audio_length)

class SimpleCleanGenerator(nn.Module):
    """Simple generator with output clamping"""
    
    def __init__(self, audio_length=8000):
        super(SimpleCleanGenerator, self).__init__()
        self.audio_length = audio_length
        
        self.encoder = nn.Sequential(
            nn.Linear(audio_length, 32),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(32, 16),
            nn.ReLU()
        )
        
        self.decoder = nn.Sequential(
            nn.Linear(16, 32),
            nn.ReLU(),
            nn.Linear(32, audio_length),
            nn.Tanh()  # Output between -1 and 1
        )
    
    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        # Clamp output to prevent extreme values
        decoded = torch.clamp(decoded, -0.95, 0.95)
        return decoded

def save_clean_audio(audio, filename, sample_rate=44100):
    """Save audio properly without corruption"""
    try:
        print(f"💾 Saving audio to {filename}")
        
        # Clean the audio
        audio = np.nan_to_num(audio, nan=0.0, posinf=0.0, neginf=0.0)
        
        # Normalize to prevent clipping
        if np.max(np.abs(audio)) > 0:
            audio = audio / np.max(np.abs(audio)) * 0.8
        
        # Clamp values
        audio = np.clip(audio, -0.95, 0.95)
        
        # Resample to 44.1kHz
        if len(audio) > 0:
            audio_44k = librosa.resample(audio, orig_sr=16000, target_sr=sample_rate)
        else:
            print("❌ Empty audio array")
            return False
        
        # Use soundfile instead of wavfile for better compatibility
        sf.write(filename, audio_44k, sample_rate, subtype='PCM_16')
        
        print(f"✅ Audio saved successfully: {len(audio_44k)} samples at {sample_rate}Hz")
        return True
        
    except Exception as e:
        print(f"❌ Error saving audio: {e}")
        return False

def main():
    print("🎵 Fixed Audio Generation")
    print("🔧 Properly saves audio without corruption")
    print("=" * 50)
    
    # Create clean dataset
    dataset = CleanAudioDataset(max_files=50)
    
    if len(dataset) == 0:
        print("❌ No clean audio files found!")
        return
    
    # Create model
    model = SimpleCleanGenerator()
    param_count = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"🧠 Model parameters: {param_count:,}")
    
    # Quick training
    model = model.to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.MSELoss()
    
    train_loader = DataLoader(dataset, batch_size=4, shuffle=True)
    
    print("🚀 Training for 5 epochs...")
    
    for epoch in range(5):
        model.train()
        epoch_loss = 0.0
        
        for batch_idx, audio_batch in enumerate(train_loader):
            audio_batch = audio_batch.to(device)
            
            optimizer.zero_grad()
            generated = model(audio_batch)
            loss = criterion(generated, audio_batch)
            loss.backward()
            
            # Gradient clipping to prevent explosion
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            
            optimizer.step()
            epoch_loss += loss.item()
        
        avg_loss = epoch_loss / len(train_loader)
        print(f"Epoch {epoch+1}/5, Loss: {avg_loss:.6f}")
    
    # Generate clean audio
    print("🎵 Generating clean Metro track...")
    
    model.eval()
    with torch.no_grad():
        # Use first sample as seed
        seed = dataset[0].unsqueeze(0).to(device)
        generated = model(seed)
        generated_audio = generated.cpu().numpy().flatten()
        
        # Clean the generated audio
        generated_audio = np.nan_to_num(generated_audio, nan=0.0, posinf=0.0, neginf=0.0)
        generated_audio = np.clip(generated_audio, -0.95, 0.95)
        
        # Extend to 3 seconds
        target_length = 16000 * 3
        if len(generated_audio) > 0:
            repeats = target_length // len(generated_audio) + 1
            extended = np.tile(generated_audio, repeats)[:target_length]
            
            # Final normalization
            if np.max(np.abs(extended)) > 0:
                extended = extended / np.max(np.abs(extended)) * 0.7
        else:
            print("❌ Generated empty audio")
            return
        
        # Save with proper method
        os.makedirs("public/ai_generated_samples", exist_ok=True)
        output_path = "public/ai_generated_samples/metro_clean_audio.wav"
        
        if save_clean_audio(extended, output_path):
            # Test the saved file
            try:
                test_audio, test_sr = sf.read(output_path)
                print(f"✅ Saved file verified: {len(test_audio)} samples at {test_sr}Hz")
                
                # Create metadata
                metadata = {
                    "filename": "metro_clean_audio.wav",
                    "producer": "metro",
                    "stemType": "full",
                    "duration": 3,
                    "generated_by": "clean_audio_generator",
                    "parameters": param_count,
                    "description": "Clean Metro beat - properly saved without corruption"
                }
                
                with open("public/ai_generated_samples/metro_clean_audio.json", "w") as f:
                    json.dump(metadata, f, indent=2)
                
                print(f"✅ Clean Metro track generated!")
                print(f"📁 File: {output_path}")
                print(f"🎵 Should play without corruption")
                
            except Exception as e:
                print(f"❌ Error verifying saved file: {e}")
        else:
            print("❌ Failed to save audio")

if __name__ == "__main__":
    main()


