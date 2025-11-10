#!/usr/bin/env python3
"""
Custom Producer AI - Individual Producer Style Learning
Trains separate AI models for each producer to learn their unique styles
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
import warnings
warnings.filterwarnings('ignore')

# Use CPU for compatibility
device = torch.device("cpu")
print(f"🔧 Using device: {device}")

class ProducerSpecificDataset(Dataset):
    """Dataset for learning individual producer styles"""
    
    def __init__(self, producer_name, max_samples=None):
        self.producer_name = producer_name
        self.samples = []
        
        print(f"📂 Loading {producer_name} samples...")
        self.load_producer_samples()
        
        if max_samples:
            self.samples = self.samples[:max_samples]
        
        print(f"✅ Loaded {len(self.samples)} {producer_name} samples")
    
    def load_producer_samples(self):
        """Load samples for specific producer"""
        # Find all files for this producer
        producer_files = []
        for root, dirs, files in os.walk('.'):
            for file in files:
                if file.endswith('.wav'):
                    file_path = os.path.join(root, file)
                    if self.is_producer_file(file_path):
                        producer_files.append(file_path)
        
        print(f"📂 Found {len(producer_files)} {self.producer_name} files")
        
        for file_path in producer_files:
            try:
                # Load audio
                audio, sr = librosa.load(file_path, sr=22050, duration=8.0)
                
                # Ensure consistent length
                target_length = 176400  # 8 seconds at 22050 Hz
                if len(audio) > target_length:
                    audio = audio[:target_length]
                elif len(audio) < target_length:
                    audio = np.pad(audio, (0, target_length - len(audio)), mode='constant')
                
                # Extract producer-specific features
                features = self.extract_producer_features(audio, sr)
                
                self.samples.append({
                    'audio': audio,
                    'features': features,
                    'file_path': file_path
                })
                
            except Exception as e:
                print(f"⚠️ Error loading {file_path}: {e}")
    
    def is_producer_file(self, file_path):
        """Check if file belongs to this producer"""
        filename = file_path.lower()
        
        if self.producer_name == 'mike_dean':
            return any(name in filename for name in ['mike', 'dean'])
        elif self.producer_name == 'pierre':
            return 'pierre' in filename
        elif self.producer_name == 'metro':
            return 'metro' in filename
        elif self.producer_name == 'f1lthy':
            return any(name in filename for name in ['f1lthy', 'filthy'])
        elif self.producer_name == 'don_cannon':
            return any(name in filename for name in ['don', 'cannon'])
        
        return False
    
    def extract_producer_features(self, audio, sr):
        """Extract features specific to this producer's style"""
        features = []
        
        # Basic audio features
        rms = np.sqrt(np.mean(audio**2))
        features.append(rms)
        
        # Tempo
        tempo, _ = librosa.beat.beat_track(y=audio, sr=sr)
        features.append(tempo / 200.0)
        
        # Spectral characteristics
        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=audio, sr=sr))
        features.append(spectral_centroid / 5000.0)
        
        spectral_rolloff = np.mean(librosa.feature.spectral_rolloff(y=audio, sr=sr))
        features.append(spectral_rolloff / 10000.0)
        
        # Harmonic vs percussive
        harmonic, percussive = librosa.effects.hpss(audio)
        harmonic_ratio = np.mean(harmonic**2) / (np.mean(harmonic**2) + np.mean(percussive**2) + 1e-8)
        features.append(harmonic_ratio)
        
        # Producer-specific characteristics
        if self.producer_name == 'mike_dean':
            # Mike Dean: Atmospheric, synth-heavy
            features.extend([0.3, 0.2, 0.9, 0.8, 0.7])  # Low bass, low drums, high synths, atmospheric, experimental
        elif self.producer_name == 'pierre':
            # Pierre: Melodic trap, clean
            features.extend([0.7, 0.8, 0.6, 0.9, 0.5])  # Medium bass, high drums, medium melody, clean, melodic
        elif self.producer_name == 'metro':
            # Metro: Dark trap, heavy 808s
            features.extend([0.9, 0.8, 0.4, 0.3, 0.8])  # High bass, high drums, low melody, dark, trap
        elif self.producer_name == 'f1lthy':
            # F1lthy: Aggressive, distorted
            features.extend([0.8, 0.9, 0.7, 0.9, 0.2])  # High bass, high drums, medium melody, aggressive, distorted
        elif self.producer_name == 'don_cannon':
            # Don Cannon: Southern trap, bounce
            features.extend([0.8, 0.7, 0.6, 0.8, 0.6])  # High bass, medium drums, medium melody, southern, bounce
        
        # MFCCs for timbre
        mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=10)
        features.extend(np.mean(mfccs, axis=1))
        
        # Chroma for harmonic content
        chroma = librosa.feature.chroma_stft(y=audio, sr=sr)
        features.extend(np.mean(chroma, axis=1))
        
        # Pad to fixed size
        while len(features) < 50:
            features.append(0.0)
        
        return np.array(features[:50], dtype=np.float32)
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        sample = self.samples[idx]
        return {
            'features': torch.FloatTensor(sample['features']),
            'audio': torch.FloatTensor(sample['audio'])
        }

class ProducerStyleGenerator(nn.Module):
    """AI generator for specific producer style"""
    
    def __init__(self, n_features=50, audio_length=176400):
        super().__init__()
        
        self.n_features = n_features
        self.audio_length = audio_length
        
        # Style encoder
        self.style_encoder = nn.Sequential(
            nn.Linear(n_features, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, 64)
        )
        
        # Audio generator
        self.audio_generator = nn.Sequential(
            nn.Linear(64, 512),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(512, 1024),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(1024, 2048),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(2048, audio_length)
        )
    
    def forward(self, features):
        # Encode style features
        encoded_style = self.style_encoder(features)
        
        # Generate audio
        generated_audio = self.audio_generator(encoded_style)
        
        return generated_audio

def train_producer_model(producer_name):
    """Train AI model for specific producer"""
    print(f"\n🚀 Training {producer_name.upper()} AI Model")
    print("=" * 50)
    
    # Create dataset
    dataset = ProducerSpecificDataset(producer_name)
    
    if len(dataset.samples) < 50:
        print(f"❌ Not enough {producer_name} samples for training (need 50+, have {len(dataset.samples)})")
        return None
    
    dataloader = DataLoader(dataset, batch_size=4, shuffle=True)
    
    # Initialize model
    model = ProducerStyleGenerator().to(device)
    
    # Loss and optimizer
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    # Training loop
    print(f"🎯 Training on {len(dataset)} {producer_name} samples")
    
    for epoch in range(100):
        total_loss = 0
        
        for batch in tqdm(dataloader, desc=f"Epoch {epoch+1}/100"):
            features = batch['features'].to(device)
            target_audio = batch['audio'].to(device)
            
            # Forward pass
            generated_audio = model(features)
            
            # Calculate loss
            loss = criterion(generated_audio, target_audio)
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(dataloader)
        if epoch % 20 == 0:
            print(f"✅ Epoch {epoch+1} - Average Loss: {avg_loss:.4f}")
    
    # Save model
    model_path = f"{producer_name}_ai_model.pth"
    torch.save({
        'model_state_dict': model.state_dict(),
        'producer_name': producer_name,
        'n_features': 50,
        'audio_length': 176400
    }, model_path)
    
    print(f"✅ {producer_name} AI model trained and saved!")
    return model

def generate_producer_beat(producer_name, duration=180):
    """Generate beat for specific producer"""
    print(f"\n🎵 Generating {producer_name.upper()} Style Beat")
    
    # Load trained model
    model_path = f"{producer_name}_ai_model.pth"
    if not os.path.exists(model_path):
        print(f"❌ Model not found: {model_path}")
        return None, None
    
    checkpoint = torch.load(model_path, map_location=device)
    model = ProducerStyleGenerator(
        n_features=checkpoint['n_features'],
        audio_length=checkpoint['audio_length']
    ).to(device)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    
    # Generate beat
    with torch.no_grad():
        # Create producer-specific features
        if producer_name == 'mike_dean':
            features = torch.tensor([0.4, 0.4, 0.8, 0.9, 0.7, 0.3, 0.2, 0.9, 0.8, 0.7] + [0.0] * 40).unsqueeze(0).to(device)
        elif producer_name == 'pierre':
            features = torch.tensor([0.7, 0.7, 0.6, 0.7, 0.5, 0.7, 0.8, 0.6, 0.9, 0.5] + [0.0] * 40).unsqueeze(0).to(device)
        elif producer_name == 'metro':
            features = torch.tensor([0.9, 0.7, 0.4, 0.3, 0.8, 0.9, 0.8, 0.4, 0.3, 0.8] + [0.0] * 40).unsqueeze(0).to(device)
        elif producer_name == 'f1lthy':
            features = torch.tensor([0.8, 0.8, 0.6, 0.5, 0.2, 0.8, 0.9, 0.7, 0.9, 0.2] + [0.0] * 40).unsqueeze(0).to(device)
        elif producer_name == 'don_cannon':
            features = torch.tensor([0.8, 0.7, 0.6, 0.7, 0.6, 0.8, 0.7, 0.6, 0.8, 0.6] + [0.0] * 40).unsqueeze(0).to(device)
        else:
            features = torch.randn(1, 50).to(device)
        
        generated_audio = model(features)
        
        # Convert to numpy
        audio_np = generated_audio[0].cpu().numpy()
        
        # Normalize audio
        if np.max(np.abs(audio_np)) > 0:
            audio_np = audio_np / np.max(np.abs(audio_np)) * 0.8
        
        # Create longer track by looping
        sample_rate = 22050
        target_length = int(sample_rate * duration)
        
        # Loop the 8-second generated audio to create full track
        loops = target_length // len(audio_np) + 1
        audio_np = np.tile(audio_np, loops)[:target_length]
        
        return audio_np, sample_rate

def main():
    print("🎵 Custom Producer AI - Individual Style Learning")
    print("=" * 60)
    print("🎯 Training separate AI models for each producer")
    print("📋 Producers: Mike Dean, Pierre, Metro, F1lthy, Don Cannon")
    print("🧠 Each model learns ONE producer's style individually")
    print()
    
    producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
    
    # Train models for each producer
    trained_models = {}
    for producer in producers:
        print(f"\n🎵 Training {producer.upper()} Model")
        model = train_producer_model(producer)
        if model is not None:
            trained_models[producer] = model
    
    # Generate beats for each producer
    for producer in trained_models.keys():
        print(f"\n🎵 Generating {producer.upper()} Beat")
        audio, sample_rate = generate_producer_beat(producer, 180)
        
        if audio is not None:
            # Save beat
            output_dir = "public/ai_generated_samples"
            os.makedirs(output_dir, exist_ok=True)
            
            filename = os.path.join(output_dir, f"{producer}_custom_ai_beat.wav")
            sf.write(filename, audio, sample_rate)
            
            # Save metadata
            metadata = {
                "id": f"{producer}_custom_ai_beat",
                "name": f"{producer.title()} Custom AI Beat",
                "producer": producer,
                "stemType": "full",
                "audio_file": f"{producer}_custom_ai_beat.wav",
                "filename": f"{producer}_custom_ai_beat.wav",
                "duration": 180,
                "sample_rate": sample_rate,
                "description": f"Custom AI-generated beat trained specifically on {producer} style"
            }
            
            metadata_file = filename.replace('.wav', '.json')
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            print(f"✅ {producer.title()} custom AI beat saved: {filename}")
    
    print("\n" + "=" * 60)
    print("✅ Custom Producer AI training completed!")
    print("🎵 Each producer now has their own AI model")
    print("🧠 This should create distinctly different beats for each producer!")

if __name__ == "__main__":
    main()


