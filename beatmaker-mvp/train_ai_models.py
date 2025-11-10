#!/usr/bin/env python3
"""
Producer-AI Training Script
Trains neural networks to generate producer-style music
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
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
from tqdm import tqdm
import json
import warnings
warnings.filterwarnings('ignore')

# Set device
device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
print(f"🚀 Using device: {device}")

class ProducerAudioDataset(Dataset):
    """Dataset for producer-style audio training"""
    
    def __init__(self, metadata_path, audio_dir, max_files=1000):
        self.metadata = pd.read_csv(metadata_path)
        self.audio_dir = audio_dir
        
        # Limit dataset size for faster training
        if len(self.metadata) > max_files:
            self.metadata = self.metadata.sample(n=max_files, random_state=42)
        
        # Prepare encoders
        self.producer_encoder = LabelEncoder()
        self.stem_encoder = LabelEncoder()
        
        self.producer_encoder.fit(self.metadata['producer'].unique())
        self.stem_encoder.fit(self.metadata['stem_type'].unique())
        
        self.producer_to_idx = {producer: idx for idx, producer in enumerate(self.producer_encoder.classes_)}
        self.stem_to_idx = {stem: idx for idx, stem in enumerate(self.stem_encoder.classes_)}
        
        print(f"📊 Dataset: {len(self.metadata)} files")
        print(f"👥 Producers: {len(self.producer_encoder.classes_)}")
        print(f"🎵 Stem types: {len(self.stem_encoder.classes_)}")
    
    def __len__(self):
        return len(self.metadata)
    
    def __getitem__(self, idx):
        row = self.metadata.iloc[idx]
        
        # Load audio
        audio_path = os.path.join(self.audio_dir, row['file_path'])
        try:
            audio, sr = librosa.load(audio_path, sr=16000, duration=2.0)  # 2 seconds max
        except:
            # Generate dummy audio if file doesn't exist
            audio = np.random.normal(0, 0.1, 32000)  # 2 seconds at 16kHz
        
        # Pad or truncate to exactly 2 seconds
        target_length = 32000
        if len(audio) < target_length:
            audio = np.pad(audio, (0, target_length - len(audio)))
        else:
            audio = audio[:target_length]
        
        # Extract features
        features = self.extract_features(audio)
        
        # Get labels
        producer_idx = self.producer_to_idx[row['producer']]
        stem_idx = self.stem_to_idx[row['stem_type']]
        
        return {
            'audio': torch.FloatTensor(audio),
            'features': torch.FloatTensor(features),
            'producer': torch.LongTensor([producer_idx]),
            'stem_type': torch.LongTensor([stem_idx]),
            'bpm': torch.FloatTensor([row['bpm']]),
            'producer_name': row['producer'],
            'stem_name': row['stem_type']
        }
    
    def extract_features(self, audio):
        """Extract audio features for conditioning"""
        try:
            # Mel-spectrogram
            mel_spec = librosa.feature.melspectrogram(y=audio, sr=16000, n_mels=64)
            mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
            
            # RMS energy
            rms = librosa.feature.rms(y=audio)[0]
            
            # Spectral features
            spectral_centroid = librosa.feature.spectral_centroid(y=audio, sr=16000)[0]
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=16000)[0]
            
            # Zero crossing rate
            zcr = librosa.feature.zero_crossing_rate(audio)[0]
            
            # Combine features
            features = np.concatenate([
                mel_spec_db.flatten()[:128],  # Flatten and pad/truncate
                rms[:16],
                spectral_centroid[:16],
                spectral_rolloff[:16],
                zcr[:16]
            ])
            
            return features
            
        except:
            # Return dummy features if extraction fails
            return np.random.normal(0, 0.1, 192)

class StemGenerator(nn.Module):
    """Neural network for generating individual stems"""
    
    def __init__(self, input_dim, producer_dim, stem_dim, hidden_dim=256):
        super(StemGenerator, self).__init__()
        
        self.input_dim = input_dim
        self.producer_dim = producer_dim
        self.stem_dim = stem_dim
        
        # Encoder
        self.encoder = nn.Sequential(
            nn.Linear(input_dim + producer_dim + stem_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU()
        )
        
        # Decoder
        self.decoder = nn.Sequential(
            nn.Linear(hidden_dim // 2, hidden_dim),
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

class ProducerAITrainer:
    """Main trainer for Producer-AI system"""
    
    def __init__(self, metadata_path, audio_dir, output_dir="ai_models"):
        self.metadata_path = metadata_path
        self.audio_dir = audio_dir
        self.output_dir = output_dir
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Load dataset
        self.dataset = ProducerAudioDataset(metadata_path, audio_dir, max_files=500)  # Limit for faster training
        
        # Split data
        self.train_data, self.val_data = train_test_split(
            self.dataset, test_size=0.2, random_state=42
        )
        
        # Create data loaders
        self.train_loader = DataLoader(self.train_data, batch_size=16, shuffle=True)
        self.val_loader = DataLoader(self.val_data, batch_size=16, shuffle=False)
        
        # Initialize model
        self.model = StemGenerator(
            input_dim=192,  # Feature dimension
            producer_dim=len(self.dataset.producer_encoder.classes_),
            stem_dim=len(self.dataset.stem_encoder.classes_)
        ).to(device)
        
        # Loss function and optimizer
        self.criterion = nn.MSELoss()
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        
        # Training history
        self.train_losses = []
        self.val_losses = []
        
        print(f"🎵 Producer-AI Trainer initialized!")
        print(f"📊 Training samples: {len(self.train_data)}")
        print(f"📊 Validation samples: {len(self.val_data)}")
        print(f"🧠 Model parameters: {sum(p.numel() for p in self.model.parameters()):,}")
    
    def train_epoch(self, epoch):
        """Train for one epoch"""
        self.model.train()
        epoch_loss = 0
        
        for batch in tqdm(self.train_loader, desc=f"Epoch {epoch+1}"):
            # Get batch data
            audio = batch['audio'].to(device)
            features = batch['features'].to(device)
            producer = batch['producer'].to(device)
            stem_type = batch['stem_type'].to(device)
            
            # Create embeddings
            producer_embedding = torch.zeros(audio.size(0), len(self.dataset.producer_encoder.classes_)).to(device)
            producer_embedding.scatter_(1, producer, 1)
            
            stem_embedding = torch.zeros(audio.size(0), len(self.dataset.stem_encoder.classes_)).to(device)
            stem_embedding.scatter_(1, stem_type, 1)
            
            # Forward pass
            self.optimizer.zero_grad()
            generated_audio = self.model(features, producer_embedding, stem_embedding)
            
            # Calculate loss
            loss = self.criterion(generated_audio, audio)
            
            # Backward pass
            loss.backward()
            self.optimizer.step()
            
            epoch_loss += loss.item()
        
        return epoch_loss / len(self.train_loader)
    
    def validate(self):
        """Validate the model"""
        self.model.eval()
        val_loss = 0
        
        with torch.no_grad():
            for batch in self.val_loader:
                audio = batch['audio'].to(device)
                features = batch['features'].to(device)
                producer = batch['producer'].to(device)
                stem_type = batch['stem_type'].to(device)
                
                # Create embeddings
                producer_embedding = torch.zeros(audio.size(0), len(self.dataset.producer_encoder.classes_)).to(device)
                producer_embedding.scatter_(1, producer, 1)
                
                stem_embedding = torch.zeros(audio.size(0), len(self.dataset.stem_encoder.classes_)).to(device)
                stem_embedding.scatter_(1, stem_type, 1)
                
                # Forward pass
                generated_audio = self.model(features, producer_embedding, stem_embedding)
                
                # Calculate loss
                loss = self.criterion(generated_audio, audio)
                val_loss += loss.item()
        
        return val_loss / len(self.val_loader)
    
    def train(self, epochs=10):
        """Train the model"""
        print(f"🎓 Starting training for {epochs} epochs...")
        
        best_val_loss = float('inf')
        
        for epoch in range(epochs):
            # Train
            train_loss = self.train_epoch(epoch)
            self.train_losses.append(train_loss)
            
            # Validate
            val_loss = self.validate()
            self.val_losses.append(val_loss)
            
            print(f"Epoch {epoch+1}/{epochs} - Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")
            
            # Save best model
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                torch.save(self.model.state_dict(), os.path.join(self.output_dir, 'best_stem_generator.pth'))
                print(f"💾 New best model saved! Val Loss: {val_loss:.4f}")
        
        # Save final model
        torch.save(self.model.state_dict(), os.path.join(self.output_dir, 'final_stem_generator.pth'))
        
        # Save training history
        history = {
            'train_losses': self.train_losses,
            'val_losses': self.val_losses,
            'best_val_loss': best_val_loss
        }
        
        with open(os.path.join(self.output_dir, 'training_history.json'), 'w') as f:
            json.dump(history, f, indent=2)
        
        print(f"✅ Training complete! Best validation loss: {best_val_loss:.4f}")
        
        return history
    
    def generate_sample(self, producer, stem_type, features=None):
        """Generate a sample with the trained model"""
        self.model.eval()
        
        with torch.no_grad():
            # Create embeddings
            producer_idx = self.dataset.producer_to_idx[producer]
            stem_idx = self.dataset.stem_to_idx[stem_type]
            
            producer_embedding = torch.zeros(1, len(self.dataset.producer_encoder.classes_)).to(device)
            producer_embedding[0, producer_idx] = 1
            
            stem_embedding = torch.zeros(1, len(self.dataset.stem_encoder.classes_)).to(device)
            stem_embedding[0, stem_idx] = 1
            
            # Use provided features or generate random ones
            if features is None:
                features = torch.randn(1, 192).to(device)
            else:
                features = torch.FloatTensor(features).unsqueeze(0).to(device)
            
            # Generate audio
            generated_audio = self.model(features, producer_embedding, stem_embedding)
            
            return generated_audio.cpu().numpy().flatten()
    
    def generate_samples(self, num_samples=10):
        """Generate sample audio files"""
        print("🎵 Generating AI samples...")
        
        samples_dir = os.path.join(self.output_dir, "ai_generated_samples")
        os.makedirs(samples_dir, exist_ok=True)
        
        producers = list(self.dataset.producer_encoder.classes_)
        stem_types = list(self.dataset.stem_encoder.classes_)
        
        for i in range(num_samples):
            producer = np.random.choice(producers)
            stem_type = np.random.choice(stem_types)
            
            # Generate sample
            generated_audio = self.generate_sample(producer, stem_type)
            
            # Save audio
            filename = f"ai_{producer}_{stem_type}_{i:03d}.wav"
            filepath = os.path.join(samples_dir, filename)
            sf.write(filepath, generated_audio, 16000)
            
            print(f"✅ Generated: {filename}")
        
        print(f"🎉 Generated {num_samples} AI samples!")

def main():
    """Main training function"""
    print("🎵 Producer-AI Training Starting...")
    print("=" * 50)
    
    # Initialize trainer
    trainer = ProducerAITrainer(
        metadata_path="dataset_12GB/metadata.csv",
        audio_dir="dataset_12GB",
        output_dir="ai_models"
    )
    
    # Train the model
    print("\n🎓 Phase 1: Training Stem Generator")
    history = trainer.train(epochs=5)  # Start with 5 epochs
    
    # Generate samples
    print("\n🎵 Phase 2: Generating AI Samples")
    trainer.generate_samples(num_samples=20)
    
    # Plot training history
    plt.figure(figsize=(10, 6))
    plt.plot(trainer.train_losses, label='Training Loss')
    plt.plot(trainer.val_losses, label='Validation Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.title('Producer-AI Training Progress')
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(trainer.output_dir, 'training_progress.png'))
    plt.close()
    
    print("\n✅ Training complete!")
    print(f"📁 Models saved to: {trainer.output_dir}")
    print(f"🎵 AI samples saved to: {trainer.output_dir}/ai_generated_samples/")
    print(f"📊 Training progress saved to: {trainer.output_dir}/training_progress.png")

if __name__ == "__main__":
    main()


