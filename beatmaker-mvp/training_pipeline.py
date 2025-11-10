#!/usr/bin/env python3
"""
Dual-Training Pipeline: Stem Generation + Full-Length Instrumentals
Implements the complete training blueprint for Producer-AI system
"""

import os
import pandas as pd
import numpy as np
import librosa
import soundfile as sf
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from sklearn.model_selection import train_test_split
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import matplotlib.pyplot as plt
from tqdm import tqdm
import json

class ProducerAIDataset(Dataset):
    """Dataset class for Producer-AI training"""
    
    def __init__(self, metadata_path, audio_dir, mode='stems'):
        self.metadata = pd.read_csv(metadata_path)
        self.audio_dir = audio_dir
        self.mode = mode
        
        # Prepare encoders
        self.producer_encoder = LabelEncoder()
        self.stem_encoder = LabelEncoder()
        
        # Fit encoders
        self.producer_encoder.fit(self.metadata['producer'].unique())
        self.stem_encoder.fit(self.metadata['stem_type'].unique())
        
        # Create producer and stem mappings
        self.producer_to_idx = {producer: idx for idx, producer in enumerate(self.producer_encoder.classes_)}
        self.stem_to_idx = {stem: idx for idx, stem in enumerate(self.stem_encoder.classes_)}
        
        print(f"📊 Dataset loaded: {len(self.metadata)} files")
        print(f"👥 Producers: {len(self.producer_encoder.classes_)}")
        print(f"🎵 Stem types: {len(self.stem_encoder.classes_)}")
    
    def __len__(self):
        return len(self.metadata)
    
    def __getitem__(self, idx):
        row = self.metadata.iloc[idx]
        
        # Load audio
        audio_path = os.path.join(self.audio_dir, row['file_path'])
        audio, sr = librosa.load(audio_path, sr=16000)
        
        # Extract features
        features = self.extract_features(audio, sr)
        
        # Get labels
        producer_idx = self.producer_to_idx[row['producer']]
        stem_idx = self.stem_to_idx[row['stem_type']]
        
        return {
            'audio': torch.FloatTensor(audio),
            'features': torch.FloatTensor(features),
            'producer': torch.LongTensor([producer_idx]),
            'stem_type': torch.LongTensor([stem_idx]),
            'bpm': torch.FloatTensor([row['bpm']]),
            'key': row['key'],
            'duration': row['duration']
        }
    
    def extract_features(self, audio, sr):
        """Extract audio features for conditioning"""
        # Mel-spectrogram
        mel_spec = librosa.feature.melspectrogram(y=audio, sr=sr, n_mels=128)
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        
        # Chroma features
        chroma = librosa.feature.chroma(y=audio, sr=sr)
        
        # Spectral features
        spectral_centroid = librosa.feature.spectral_centroid(y=audio, sr=sr)
        spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr)
        
        # Combine features
        features = np.concatenate([
            mel_spec_db.flatten()[:128],  # Flatten and pad/truncate
            chroma.flatten()[:12],
            spectral_centroid.flatten()[:1],
            spectral_rolloff.flatten()[:1]
        ])
        
        return features

class StemGenerationModel(nn.Module):
    """Model for generating individual stems"""
    
    def __init__(self, input_dim, producer_dim, stem_dim, hidden_dim=512):
        super(StemGenerationModel, self).__init__()
        
        self.input_dim = input_dim
        self.producer_dim = producer_dim
        self.stem_dim = stem_dim
        
        # Encoder
        self.encoder = nn.Sequential(
            nn.Linear(input_dim + producer_dim + stem_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU()
        )
        
        # Decoder
        self.decoder = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 32000)  # 2 seconds at 16kHz
        )
        
    def forward(self, features, producer_embedding, stem_embedding):
        # Combine inputs
        x = torch.cat([features, producer_embedding, stem_embedding], dim=1)
        
        # Encode
        encoded = self.encoder(x)
        
        # Decode to audio
        audio = self.decoder(encoded)
        
        return audio

class FullLengthModel(nn.Module):
    """Model for generating full-length instrumentals"""
    
    def __init__(self, producer_dim, duration_dim, hidden_dim=512):
        super(FullLengthModel, self).__init__()
        
        self.producer_dim = producer_dim
        self.duration_dim = duration_dim
        
        # Multi-track generator
        self.generator = nn.Sequential(
            nn.Linear(producer_dim + duration_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 4 * 480000)  # 4 tracks, 30 seconds at 16kHz
        )
        
    def forward(self, producer_embedding, duration):
        # Combine inputs
        x = torch.cat([producer_embedding, duration], dim=1)
        
        # Generate multi-track audio
        multi_track = self.generator(x)
        
        # Reshape to [batch, tracks, samples]
        multi_track = multi_track.view(-1, 4, 480000)
        
        return multi_track

class ProducerAITrainer:
    """Main trainer class for Producer-AI system"""
    
    def __init__(self, metadata_path, audio_dir, output_dir="training_output"):
        self.metadata_path = metadata_path
        self.audio_dir = audio_dir
        self.output_dir = output_dir
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Load dataset
        self.dataset = ProducerAIDataset(metadata_path, audio_dir)
        
        # Split data
        self.train_data, self.val_data = train_test_split(
            self.dataset, test_size=0.2, random_state=42
        )
        
        # Create data loaders
        self.train_loader = DataLoader(self.train_data, batch_size=32, shuffle=True)
        self.val_loader = DataLoader(self.val_data, batch_size=32, shuffle=False)
        
        # Initialize models
        self.stem_model = StemGenerationModel(
            input_dim=142,  # Feature dimension
            producer_dim=len(self.dataset.producer_encoder.classes_),
            stem_dim=len(self.dataset.stem_encoder.classes_)
        )
        
        self.full_length_model = FullLengthModel(
            producer_dim=len(self.dataset.producer_encoder.classes_),
            duration_dim=1
        )
        
        # Loss functions
        self.mse_loss = nn.MSELoss()
        self.l1_loss = nn.L1Loss()
        
        # Optimizers
        self.stem_optimizer = optim.Adam(self.stem_model.parameters(), lr=0.001)
        self.full_length_optimizer = optim.Adam(self.full_length_model.parameters(), lr=0.001)
        
        print("🎵 Producer-AI Trainer initialized!")
        print(f"📊 Training samples: {len(self.train_data)}")
        print(f"📊 Validation samples: {len(self.val_data)}")
    
    def train_stem_model(self, epochs=10):
        """Train the stem generation model"""
        print("🎹 Training stem generation model...")
        
        self.stem_model.train()
        train_losses = []
        
        for epoch in range(epochs):
            epoch_loss = 0
            
            for batch in tqdm(self.train_loader, desc=f"Epoch {epoch+1}/{epochs}"):
                # Get batch data
                audio = batch['audio']
                features = batch['features']
                producer = batch['producer']
                stem_type = batch['stem_type']
                
                # Create embeddings
                producer_embedding = torch.zeros(audio.size(0), len(self.dataset.producer_encoder.classes_))
                producer_embedding.scatter_(1, producer, 1)
                
                stem_embedding = torch.zeros(audio.size(0), len(self.dataset.stem_encoder.classes_))
                stem_embedding.scatter_(1, stem_type, 1)
                
                # Forward pass
                self.stem_optimizer.zero_grad()
                generated_audio = self.stem_model(features, producer_embedding, stem_embedding)
                
                # Calculate loss
                loss = self.mse_loss(generated_audio, audio)
                
                # Backward pass
                loss.backward()
                self.stem_optimizer.step()
                
                epoch_loss += loss.item()
            
            avg_loss = epoch_loss / len(self.train_loader)
            train_losses.append(avg_loss)
            
            print(f"Epoch {epoch+1}/{epochs} - Loss: {avg_loss:.4f}")
        
        # Save model
        torch.save(self.stem_model.state_dict(), os.path.join(self.output_dir, 'stem_model.pth'))
        
        return train_losses
    
    def train_full_length_model(self, epochs=5):
        """Train the full-length instrumental model"""
        print("🎼 Training full-length instrumental model...")
        
        self.full_length_model.train()
        train_losses = []
        
        for epoch in range(epochs):
            epoch_loss = 0
            
            for batch in tqdm(self.train_loader, desc=f"Epoch {epoch+1}/{epochs}"):
                # Get batch data
                producer = batch['producer']
                duration = batch['duration'].unsqueeze(1)
                
                # Create producer embedding
                producer_embedding = torch.zeros(producer.size(0), len(self.dataset.producer_encoder.classes_))
                producer_embedding.scatter_(1, producer, 1)
                
                # Forward pass
                self.full_length_optimizer.zero_grad()
                generated_multi_track = self.full_length_model(producer_embedding, duration)
                
                # For now, use a simple loss (in practice, you'd have multi-track targets)
                # This is a placeholder - you'd need actual multi-track training data
                dummy_target = torch.zeros_like(generated_multi_track)
                loss = self.mse_loss(generated_multi_track, dummy_target)
                
                # Backward pass
                loss.backward()
                self.full_length_optimizer.step()
                
                epoch_loss += loss.item()
            
            avg_loss = epoch_loss / len(self.train_loader)
            train_losses.append(avg_loss)
            
            print(f"Epoch {epoch+1}/{epochs} - Loss: {avg_loss:.4f}")
        
        # Save model
        torch.save(self.full_length_model.state_dict(), os.path.join(self.output_dir, 'full_length_model.pth'))
        
        return train_losses
    
    def generate_stem(self, producer, stem_type, features=None):
        """Generate a single stem"""
        self.stem_model.eval()
        
        with torch.no_grad():
            # Create embeddings
            producer_idx = self.dataset.producer_to_idx[producer]
            stem_idx = self.dataset.stem_to_idx[stem_type]
            
            producer_embedding = torch.zeros(1, len(self.dataset.producer_encoder.classes_))
            producer_embedding[0, producer_idx] = 1
            
            stem_embedding = torch.zeros(1, len(self.dataset.stem_encoder.classes_))
            stem_embedding[0, stem_idx] = 1
            
            # Use default features if none provided
            if features is None:
                features = torch.zeros(1, 142)
            
            # Generate audio
            generated_audio = self.stem_model(features, producer_embedding, stem_embedding)
            
            return generated_audio.numpy().flatten()
    
    def generate_full_instrumental(self, producer, duration=30):
        """Generate a full-length instrumental"""
        self.full_length_model.eval()
        
        with torch.no_grad():
            # Create embeddings
            producer_idx = self.dataset.producer_to_idx[producer]
            producer_embedding = torch.zeros(1, len(self.dataset.producer_encoder.classes_))
            producer_embedding[0, producer_idx] = 1
            
            duration_tensor = torch.FloatTensor([[duration]])
            
            # Generate multi-track audio
            generated_multi_track = self.full_length_model(producer_embedding, duration_tensor)
            
            return generated_multi_track.numpy()
    
    def save_generated_samples(self, num_samples=5):
        """Generate and save sample audio files"""
        print("🎵 Generating sample audio files...")
        
        samples_dir = os.path.join(self.output_dir, "generated_samples")
        os.makedirs(samples_dir, exist_ok=True)
        
        producers = list(self.dataset.producer_encoder.classes_)
        stem_types = list(self.dataset.stem_encoder.classes_)
        
        # Generate stem samples
        for i in range(num_samples):
            producer = np.random.choice(producers)
            stem_type = np.random.choice(stem_types)
            
            # Generate stem
            generated_audio = self.generate_stem(producer, stem_type)
            
            # Save audio
            filename = f"generated_{producer}_{stem_type}_{i:03d}.wav"
            filepath = os.path.join(samples_dir, filename)
            sf.write(filepath, generated_audio, 16000)
            
            print(f"✅ Generated: {filename}")
        
        # Generate full instrumental samples
        for i in range(3):
            producer = np.random.choice(producers)
            
            # Generate full instrumental
            generated_multi_track = self.generate_full_instrumental(producer, duration=10)
            
            # Save each track
            for track_idx, track_name in enumerate(['drums', 'bass', 'synths', 'fx']):
                filename = f"full_{producer}_{track_name}_{i:03d}.wav"
                filepath = os.path.join(samples_dir, filename)
                sf.write(filepath, generated_multi_track[0, track_idx], 16000)
            
            print(f"✅ Generated full instrumental: {producer} #{i+1}")

def main():
    """Main training pipeline"""
    print("🎵 Producer-AI Dual-Training Pipeline")
    print("=" * 50)
    
    # Initialize trainer
    trainer = ProducerAITrainer(
        metadata_path="dataset_12GB/metadata.csv",
        audio_dir="dataset_12GB",
        output_dir="training_output"
    )
    
    # Train stem model
    print("\n🎹 Phase 1: Training Stem Generation Model")
    stem_losses = trainer.train_stem_model(epochs=5)
    
    # Train full-length model
    print("\n🎼 Phase 2: Training Full-Length Instrumental Model")
    full_length_losses = trainer.train_full_length_model(epochs=3)
    
    # Generate samples
    print("\n🎵 Phase 3: Generating Sample Audio")
    trainer.save_generated_samples(num_samples=10)
    
    # Save training history
    history = {
        'stem_losses': stem_losses,
        'full_length_losses': full_length_losses
    }
    
    with open(os.path.join(trainer.output_dir, 'training_history.json'), 'w') as f:
        json.dump(history, f, indent=2)
    
    print("\n✅ Training complete!")
    print(f"📁 Models saved to: {trainer.output_dir}")
    print(f"🎵 Sample audio saved to: {trainer.output_dir}/generated_samples")

if __name__ == "__main__":
    main()


