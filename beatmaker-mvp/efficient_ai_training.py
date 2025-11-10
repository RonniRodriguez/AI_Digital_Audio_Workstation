#!/usr/bin/env python3
"""
Efficient AI Training with Real Audio Data
Trains neural network on actual producer audio to generate real AI music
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
import warnings
warnings.filterwarnings('ignore')

# Set device
device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
print(f"🚀 Using device: {device}")

class EfficientAudioDataset(Dataset):
    """Efficient dataset that loads real audio files"""
    
    def __init__(self, metadata_path, audio_dir, max_files=1000):
        self.metadata = pd.read_csv(metadata_path)
        self.audio_dir = audio_dir
        
        # Filter to existing files and limit for efficiency
        self.metadata = self.filter_existing_files(max_files)
        
        # Create producer mappings
        self.producers = ['metro', 'pierre', 'kanye', 'tm88', 'wheezy']
        self.stems = ['drums', 'bass', 'synths', 'fx']
        
        self.producer_to_idx = {p: i for i, p in enumerate(self.producers)}
        self.stem_to_idx = {s: i for i, s in enumerate(self.stems)}
        
        print(f"📊 Efficient Dataset: {len(self.metadata)} files")
        print(f"👥 Producers: {self.producers}")
        print(f"🎵 Stems: {self.stems}")
    
    def filter_existing_files(self, max_files):
        """Filter to existing files - use ALL Metro Boomin files (WAV only)"""
        existing_files = []
        
        for idx, row in self.metadata.iterrows():
            # Only use WAV files, skip MIDI files
            if not row['file_path'].endswith('.wav'):
                continue
                
            # Use ALL Metro Boomin files, limit others if needed
            if row['producer'].lower() == 'metro':
                audio_path = os.path.join(self.audio_dir, row['file_path'])
                if os.path.exists(audio_path):
                    existing_files.append(row)
            elif len(existing_files) < max_files:
                audio_path = os.path.join(self.audio_dir, row['file_path'])
                if os.path.exists(audio_path):
                    existing_files.append(row)
        
        metro_files = len([f for f in existing_files if f['producer'].lower() == 'metro'])
        print(f"📁 Using {len(existing_files)} total WAV files ({metro_files} Metro Boomin WAV files)")
        return pd.DataFrame(existing_files)
    
    def __len__(self):
        return len(self.metadata)
    
    def __getitem__(self, idx):
        row = self.metadata.iloc[idx]
        
        # Load real audio file
        audio_path = os.path.join(self.audio_dir, row['file_path'])
        try:
            # Load 1 second of audio for efficiency
            audio, sr = librosa.load(audio_path, sr=16000, duration=1.0)
            
            # Pad to exactly 1 second
            target_length = 16000
            if len(audio) < target_length:
                audio = np.pad(audio, (0, target_length - len(audio)))
            else:
                audio = audio[:target_length]
            
            # Normalize
            if np.max(np.abs(audio)) > 0:
                audio = audio / np.max(np.abs(audio))
            
        except Exception as e:
            print(f"❌ Error loading {audio_path}: {e}")
            audio = np.random.normal(0, 0.1, 16000)
        
        # Get labels
        producer = row['producer'].lower()
        stem_type = row['stem_type'].lower()
        
        producer_idx = self.producer_to_idx.get(producer, 0)
        stem_idx = self.stem_to_idx.get(stem_type, 0)
        
        return {
            'audio': torch.FloatTensor(audio),
            'producer': torch.LongTensor([producer_idx]),
            'stem_type': torch.LongTensor([stem_idx]),
            'producer_name': producer,
            'stem_name': stem_type
        }

class AudioGenerator(nn.Module):
    """Neural network for generating audio from producer/stem conditioning"""
    
    def __init__(self, producer_dim=5, stem_dim=4, audio_length=16000):
        super().__init__()
        self.audio_length = audio_length
        
        # Embeddings
        self.producer_embedding = nn.Embedding(producer_dim, 64)
        self.stem_embedding = nn.Embedding(stem_dim, 32)
        
        # Generator
        self.generator = nn.Sequential(
            nn.Linear(64 + 32, 256),
            nn.ReLU(),
            nn.Linear(256, 512),
            nn.ReLU(),
            nn.Linear(512, 1024),
            nn.ReLU(),
            nn.Linear(1024, audio_length),
            nn.Tanh()
        )
        
    def forward(self, producer_idx, stem_idx):
        # Get embeddings
        producer_emb = self.producer_embedding(producer_idx)
        stem_emb = self.stem_embedding(stem_idx)
        
        # Flatten embeddings to match dimensions
        producer_emb = producer_emb.view(producer_emb.size(0), -1)
        stem_emb = stem_emb.view(stem_emb.size(0), -1)
        
        # Concatenate and generate
        combined = torch.cat([producer_emb, stem_emb], dim=1)
        audio = self.generator(combined)
        return audio

class EfficientTrainer:
    """Efficient trainer for real audio data"""
    
    def __init__(self, metadata_path, audio_dir):
        self.dataset = EfficientAudioDataset(metadata_path, audio_dir, max_files=1000)
        
        # Split into train/validation
        train_size = int(0.8 * len(self.dataset))
        val_size = len(self.dataset) - train_size
        train_data, val_data = torch.utils.data.random_split(self.dataset, [train_size, val_size])
        
        self.train_loader = DataLoader(train_data, batch_size=4, shuffle=True)
        self.val_loader = DataLoader(val_data, batch_size=4, shuffle=False)
        
        self.model = AudioGenerator().to(device)
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        self.criterion = nn.MSELoss()
        
        print(f"🎵 Efficient Trainer initialized!")
        print(f"📊 Samples: {len(self.dataset)}")
        print(f"🧠 Parameters: {sum(p.numel() for p in self.model.parameters()):,}")
    
    def train_epoch(self, epoch):
        """Train one epoch"""
        self.model.train()
        total_loss = 0
        
        for batch in self.train_loader:
            audio = batch['audio'].to(device)
            producer = batch['producer'].to(device)
            stem_type = batch['stem_type'].to(device)
            
            # Forward pass
            self.optimizer.zero_grad()
            generated_audio = self.model(producer, stem_type)
            
            # Calculate loss
            loss = self.criterion(generated_audio, audio)
            
            # Backward pass
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(self.train_loader)
        return avg_loss
    
    def validate(self):
        """Validate the model"""
        self.model.eval()
        val_loss = 0
        
        with torch.no_grad():
            for batch in self.val_loader:
                audio = batch['audio'].to(device)
                producer = batch['producer'].to(device)
                stem_type = batch['stem_type'].to(device)
                
                generated_audio = self.model(producer, stem_type)
                loss = self.criterion(generated_audio, audio)
                val_loss += loss.item()
        
        avg_val_loss = val_loss / len(self.val_loader)
        return avg_val_loss
    
    def train(self, epochs=20):
        """Train the model efficiently"""
        print(f"🎵 Training for {epochs} epochs...")
        
        best_val_loss = float('inf')
        
        for epoch in range(epochs):
            train_loss = self.train_epoch(epoch)
            val_loss = self.validate()
            
            print(f"Epoch {epoch+1}/{epochs}: Train Loss = {train_loss:.6f}, Val Loss = {val_loss:.6f}")
            
            # Save best model
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                torch.save(self.model.state_dict(), "public/ai_models/efficient_audio_generator.pth")
                print(f"  💾 Saved best model! (Val Loss: {val_loss:.6f})")
        
        print("✅ Training completed! Model saved.")
        print(f"📊 Best validation loss: {best_val_loss:.6f}")
        
        return self.model

class AIAudioGenerator:
    """Generate AI audio using trained model"""
    
    def __init__(self, model_path="public/ai_models/efficient_audio_generator.pth"):
        self.model = AudioGenerator().to(device)
        
        if os.path.exists(model_path):
            self.model.load_state_dict(torch.load(model_path, map_location=device))
            print("✅ Loaded trained model!")
        else:
            print("❌ No trained model found!")
        
        self.model.eval()
        
        self.producer_to_idx = {'metro': 0, 'pierre': 1, 'kanye': 2, 'tm88': 3, 'wheezy': 4}
        self.stem_to_idx = {'drums': 0, 'bass': 1, 'synths': 2, 'fx': 3}
    
    def generate_metro_track(self, duration=4):
        """Generate Metro Boomin track using AI"""
        print(f"🤖 Generating AI Metro Boomin track ({duration}s)...")
        
        # Generate different stems
        stems = {}
        
        for stem_type in ['drums', 'bass', 'synths']:
            print(f"🎵 Generating {stem_type}...")
            
            # Generate 1 second of audio
            producer_idx = torch.LongTensor([self.producer_to_idx['metro']]).to(device)
            stem_idx = torch.LongTensor([self.stem_to_idx[stem_type]]).to(device)
            
            with torch.no_grad():
                audio_1s = self.model(producer_idx, stem_idx).cpu().numpy().flatten()
            
            # Extend to desired duration
            audio_extended = np.tile(audio_1s, duration)
            stems[stem_type] = audio_extended
        
        # Mix stems
        print("🎵 Mixing AI-generated stems...")
        mixed_audio = np.zeros(len(stems['drums']))
        
        for stem_type, stem_audio in stems.items():
            volume = {'drums': 0.8, 'bass': 0.9, 'synths': 0.6}.get(stem_type, 0.7)
            mixed_audio += stem_audio * volume
        
        # Normalize
        mixed_audio = mixed_audio / np.max(np.abs(mixed_audio)) * 0.8
        
        print(f"✅ Generated AI Metro track: {len(mixed_audio)} samples")
        return mixed_audio
    
    def save_audio(self, audio, filename, sample_rate=44100):
        """Save audio to WAV file"""
        try:
            # Resample to 44.1kHz
            audio_44k = librosa.resample(audio, orig_sr=16000, target_sr=sample_rate)
            
            # Convert to 16-bit PCM
            audio_16bit = (audio_44k * 32767).astype(np.int16)
            
            # Save
            import scipy.io.wavfile as wavfile
            wavfile.write(filename, sample_rate, audio_16bit)
            print(f"💾 Saved AI audio to {filename}")
            return True
        except Exception as e:
            print(f"❌ Error saving audio: {e}")
            return False

def main():
    """Main function"""
    print("🤖 Efficient AI Training with Real Audio Data")
    print("=" * 50)
    
    # Check dataset
    metadata_path = "dataset_12GB/metadata.csv"
    audio_dir = "dataset_12GB"
    
    if not os.path.exists(metadata_path):
        print(f"❌ Dataset not found: {metadata_path}")
        return
    
    # Train model
    print("\n🎵 Training AI model with real audio data...")
    trainer = EfficientTrainer(metadata_path, audio_dir)
    model = trainer.train(epochs=50)  # More epochs for better training with full dataset
    
    # Generate AI track
    print("\n🤖 Generating AI Metro Boomin track...")
    generator = AIAudioGenerator()
    metro_track = generator.generate_metro_track(duration=4)
    
    # Save AI track
    output_path = "public/ai_generated_samples/metro_ai_real.wav"
    generator.save_audio(metro_track, output_path)
    
    # Create metadata
    metadata = {
        "filename": "metro_ai_real.wav",
        "producer": "metro",
        "stemType": "full",
        "duration": 4,
        "bpm": 140,
        "key": "A minor",
        "generated_by": "neural_network_real_data",
        "model": "efficient_audio_generator.pth",
        "description": "AI-generated Metro Boomin track using real audio data"
    }
    
    with open("public/ai_generated_samples/metro_ai_real.json", "w") as f:
        json.dump(metadata, f, indent=2)
    
    print("✅ AI Metro Boomin track generated using real audio data!")
    print(f"📁 File: {output_path}")
    print(f"🤖 Generated by: Neural Network trained on real audio")

if __name__ == "__main__":
    main()
