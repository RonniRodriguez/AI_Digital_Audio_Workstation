#!/usr/bin/env python3
"""
Producer Style AI - Real AI that learns producer styles
Like voice cloning but for beats - learns Metro Boomin, Mike Dean, F1lthy styles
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

class ProducerStyleDataset(Dataset):
    """Dataset for learning producer styles from real beats"""
    
    def __init__(self, max_samples=None):
        self.samples = []
        self.producer_map = {"metro": 0, "mike_dean": 1, "f1lthy": 2}
        
        # Load real producer beats
        print("📂 Loading producer beats for style learning...")
        self.load_producer_beats()
        
        if max_samples:
            self.samples = self.samples[:max_samples]
        
        print(f"✅ Loaded {len(self.samples)} producer beats for style learning")
    
    def load_producer_beats(self):
        """Load real producer beats to learn their styles"""
        # Find all beat files
        beat_files = []
        for root, dirs, files in os.walk('.'):
            for file in files:
                if file.endswith('.wav') and any(producer in file.lower() for producer in ['metro', 'mike', 'f1lthy', 'tm88', 'pierre', 'kanye', 'wheezy']):
                    beat_files.append(os.path.join(root, file))
        
        print(f"📂 Found {len(beat_files)} producer beat files")
        
        for file_path in beat_files:
            try:
                # Determine producer style
                producer = self.detect_producer_style(file_path)
                
                # Load audio
                audio, sr = librosa.load(file_path, sr=22050, duration=4.0)  # 4 second clips for consistency
                
                # Ensure exact length (88200 samples = 4 seconds at 22050 Hz)
                target_length = 88200
                if len(audio) > target_length:
                    audio = audio[:target_length]
                elif len(audio) < target_length:
                    # Pad with zeros if too short
                    audio = np.pad(audio, (0, target_length - len(audio)), mode='constant')
                
                # Extract style features
                style_features = self.extract_style_features(audio, sr, producer)
                
                self.samples.append({
                    'audio': audio,
                    'style_features': style_features,
                    'producer': producer,
                    'producer_id': self.producer_map[producer],
                    'file_path': file_path
                })
                
                print(f"✅ Loaded: {os.path.basename(file_path)} -> {producer} style")
                
            except Exception as e:
                print(f"⚠️ Error loading {file_path}: {e}")
    
    def detect_producer_style(self, file_path):
        """Detect producer style from filename"""
        filename = file_path.lower()
        
        if 'metro' in filename:
            return 'metro'
        elif 'mike' in filename or 'dean' in filename:
            return 'mike_dean'
        elif 'f1lthy' in filename or 'filthy' in filename:
            return 'f1lthy'
        elif 'tm88' in filename:
            return 'metro'  # TM88 similar to Metro
        elif 'pierre' in filename:
            return 'metro'  # Pierre similar to Metro
        elif 'kanye' in filename:
            return 'mike_dean'  # Kanye often works with Mike Dean
        elif 'wheezy' in filename:
            return 'metro'  # Wheezy similar to Metro
        else:
            return 'metro'  # Default to Metro
    
    def extract_style_features(self, audio, sr, producer):
        """Extract features that define producer style"""
        features = []
        
        # Tempo and rhythm features
        tempo, _ = librosa.beat.beat_track(y=audio, sr=sr)
        features.append(tempo / 200.0)  # Normalize tempo
        
        # Energy and dynamics
        rms = np.sqrt(np.mean(audio**2))
        features.append(rms)
        
        # Spectral characteristics
        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=audio, sr=sr))
        features.append(spectral_centroid / 5000.0)  # Normalize
        
        spectral_rolloff = np.mean(librosa.feature.spectral_rolloff(y=audio, sr=sr))
        features.append(spectral_rolloff / 10000.0)  # Normalize
        
        # Harmonic vs percussive
        harmonic, percussive = librosa.effects.hpss(audio)
        harmonic_ratio = np.mean(harmonic**2) / (np.mean(harmonic**2) + np.mean(percussive**2) + 1e-8)
        features.append(harmonic_ratio)
        
        # Producer-specific characteristics
        if producer == 'metro':
            # Metro: Heavy 808s, trap drums, dark melodies
            features.extend([0.8, 0.9, 0.7])  # High bass, high drums, medium melody
        elif producer == 'mike_dean':
            # Mike Dean: Synth-heavy, atmospheric, experimental
            features.extend([0.6, 0.5, 0.9])  # Medium bass, low drums, high synths
        elif producer == 'f1lthy':
            # F1lthy: Aggressive, distorted, hard-hitting
            features.extend([0.9, 0.8, 0.8])  # High bass, high drums, high distortion
        
        # MFCCs for timbre
        mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=8)
        features.extend(np.mean(mfccs, axis=1))
        
        # Chroma for harmonic content
        chroma = librosa.feature.chroma_stft(y=audio, sr=sr)
        features.extend(np.mean(chroma, axis=1))
        
        # Pad to fixed size
        while len(features) < 32:
            features.append(0.0)
        
        return np.array(features[:32], dtype=np.float32)
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        sample = self.samples[idx]
        return {
            'style_features': torch.FloatTensor(sample['style_features']),
            'producer_id': torch.LongTensor([sample['producer_id']]),
            'audio': torch.FloatTensor(sample['audio']),
            'producer': sample['producer']
        }

class ProducerStyleGenerator(nn.Module):
    """AI that generates beats in producer styles"""
    
    def __init__(self, n_producers=3, n_features=32, audio_length=88200):  # 4 seconds at 22050 Hz
        super().__init__()
        
        self.n_producers = n_producers
        self.n_features = n_features
        self.audio_length = audio_length
        
        # Style encoder
        self.style_encoder = nn.Sequential(
            nn.Linear(n_features, 128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32)
        )
        
        # Producer embedding
        self.producer_embedding = nn.Embedding(n_producers, 16)
        
        # Audio generator (like a vocoder but for beats)
        self.audio_generator = nn.Sequential(
            nn.Linear(32 + 16, 256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, 512),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(512, 1024),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(1024, audio_length)
        )
    
    def forward(self, style_features, producer_id):
        # Encode style features
        encoded_style = self.style_encoder(style_features)
        
        # Get producer embedding
        producer_emb = self.producer_embedding(producer_id.squeeze())
        
        # Ensure same dimensions
        if producer_emb.dim() == 1:
            producer_emb = producer_emb.unsqueeze(0)
        
        # Combine style and producer info
        combined = torch.cat([encoded_style, producer_emb], dim=1)
        
        # Generate audio
        generated_audio = self.audio_generator(combined)
        
        return generated_audio

def train_producer_style_ai():
    """Train the producer style AI"""
    print("\n🚀 Training Producer Style AI")
    print("=" * 60)
    
    # Create dataset
    dataset = ProducerStyleDataset()
    
    if len(dataset.samples) == 0:
        print("❌ No producer beats found for training!")
        return None, None
    
    dataloader = DataLoader(dataset, batch_size=4, shuffle=True)
    
    # Initialize model
    model = ProducerStyleGenerator(n_producers=len(dataset.producer_map)).to(device)
    
    # Loss and optimizer
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    # Training loop
    print(f"🎯 Training on {len(dataset)} producer beats")
    
    for epoch in range(100):
        total_loss = 0
        
        for batch in tqdm(dataloader, desc=f"Epoch {epoch+1}/100"):
            style_features = batch['style_features'].to(device)
            producer_id = batch['producer_id'].to(device)
            target_audio = batch['audio'].to(device)
            
            # Forward pass
            generated_audio = model(style_features, producer_id)
            
            # Calculate loss
            loss = criterion(generated_audio, target_audio)
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(dataloader)
        print(f"✅ Epoch {epoch+1} - Average Loss: {avg_loss:.4f}")
    
    # Save model
    torch.save({
        'model_state_dict': model.state_dict(),
        'producer_map': dataset.producer_map,
        'n_producers': len(dataset.producer_map)
    }, 'producer_style_ai_model.pth')
    
    print("✅ Producer style AI model trained and saved!")
    return model, dataset.producer_map

def generate_producer_beat(model=None, producer_map=None, producer="metro", duration=120):
    """Generate a beat in the style of a specific producer"""
    if model is None:
        # Load trained model
        checkpoint = torch.load('producer_style_ai_model.pth', map_location=device)
        n_producers = checkpoint['n_producers']
        producer_map = checkpoint['producer_map']
        
        model = ProducerStyleGenerator(n_producers=n_producers).to(device)
        model.load_state_dict(checkpoint['model_state_dict'])
        model.eval()
    
    print(f"\n🎵 Generating {producer} Style Beat")
    
    # Get producer ID
    producer_id = producer_map.get(producer, 0)
    
    # Generate beat
    with torch.no_grad():
        # Create style features for the producer
        if producer == 'metro':
            style_features = torch.tensor([0.7, 0.8, 0.6, 0.7, 0.3, 0.8, 0.9, 0.7] + [0.0] * 24).unsqueeze(0).to(device)
        elif producer == 'mike_dean':
            style_features = torch.tensor([0.5, 0.6, 0.8, 0.9, 0.7, 0.6, 0.5, 0.9] + [0.0] * 24).unsqueeze(0).to(device)
        elif producer == 'f1lthy':
            style_features = torch.tensor([0.8, 0.9, 0.7, 0.6, 0.2, 0.9, 0.8, 0.8] + [0.0] * 24).unsqueeze(0).to(device)
        else:
            style_features = torch.randn(1, 32).to(device)
        
        producer_tensor = torch.LongTensor([producer_id]).to(device)
        
        generated_audio = model(style_features, producer_tensor)
        
        # Convert to numpy
        audio_np = generated_audio[0].cpu().numpy()
        
        # Normalize audio
        if np.max(np.abs(audio_np)) > 0:
            audio_np = audio_np / np.max(np.abs(audio_np)) * 0.8
        
        # Create longer track by looping
        sample_rate = 22050
        target_length = int(sample_rate * duration)
        
        # Loop the 4-second generated audio to create full track
        loops = target_length // len(audio_np) + 1
        audio_np = np.tile(audio_np, loops)[:target_length]
        
        return audio_np, sample_rate

def main():
    print("🎵 Producer Style AI - Real AI for Beat Generation")
    print("=" * 60)
    print("📋 This trains AI to learn producer styles like voice cloning")
    print("🎯 Goal: Generate beats in Metro Boomin, Mike Dean, F1lthy styles")
    print("🧠 Uses real AI learning from producer characteristics")
    print()
    
    # Train model
    model, producer_map = train_producer_style_ai()
    
    if model is None:
        print("❌ Training failed - no producer beats found")
        return
    
    # Generate beats for each producer
    producers = ['metro', 'mike_dean', 'f1lthy']
    
    for producer in producers:
        print(f"\n🎵 Generating {producer.upper()} Style Beat")
        audio, sample_rate = generate_producer_beat(model, producer_map, producer, 120)
        
        # Save beat
        output_dir = "public/ai_generated_samples"
        os.makedirs(output_dir, exist_ok=True)
        
        filename = os.path.join(output_dir, f"{producer}_style_ai_beat.wav")
        sf.write(filename, audio, sample_rate)
        
        # Save metadata
        metadata = {
            "id": f"{producer}_style_ai_beat",
            "name": f"{producer.title()} Style AI Beat",
            "producer": producer,
            "stemType": "full",
            "audio_file": f"{producer}_style_ai_beat.wav",
            "filename": f"{producer}_style_ai_beat.wav",
            "duration": 120,
            "sample_rate": sample_rate,
            "description": f"AI-generated beat in {producer} style using real AI learning"
        }
        
        metadata_file = filename.replace('.wav', '.json')
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✅ {producer.title()} style beat saved: {filename}")
    
    print("\n" + "=" * 60)
    print("✅ Producer Style AI training completed!")
    print("🎵 Generated beats for Metro Boomin, Mike Dean, and F1lthy styles")
    print("🧠 This is REAL AI learning producer characteristics!")

if __name__ == "__main__":
    main()
