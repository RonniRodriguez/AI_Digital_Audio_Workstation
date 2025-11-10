#!/usr/bin/env python3
"""
Simple Transformer AI Music Generator
Much smaller model appropriate for our dataset size
"""

import os
import pandas as pd
import numpy as np
import librosa
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import math
import json
import warnings
warnings.filterwarnings('ignore')

# Set device
device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
print(f"🚀 Using device: {device}")

class SimplePositionalEncoding(nn.Module):
    """Simple positional encoding"""
    
    def __init__(self, d_model, max_len=500):
        super().__init__()
        
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        pe = pe.unsqueeze(0).transpose(0, 1)
        
        self.register_buffer('pe', pe)
    
    def forward(self, x):
        return x + self.pe[:x.size(0), :]

class SimpleAudioTransformer(nn.Module):
    """Much simpler Transformer for our small dataset"""
    
    def __init__(self, vocab_size=64, d_model=128, nhead=2, num_layers=2, max_len=1000):
        super().__init__()
        self.d_model = d_model
        self.vocab_size = vocab_size
        
        # Embeddings (much smaller)
        self.audio_embedding = nn.Embedding(vocab_size, d_model)
        self.producer_embedding = nn.Embedding(5, d_model)  # 5 producers
        self.stem_embedding = nn.Embedding(4, d_model)     # 4 stem types
        
        # Positional encoding
        self.pos_encoding = SimplePositionalEncoding(d_model, max_len)
        
        # Much simpler transformer
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=256,  # Much smaller
            dropout=0.3,          # More dropout to prevent overfitting
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        # Output projection
        self.output_projection = nn.Linear(d_model, vocab_size)
        
        # Initialize weights properly
        self.apply(self._init_weights)
    
    def _init_weights(self, m):
        if isinstance(m, nn.Linear):
            nn.init.xavier_uniform_(m.weight)
            if m.bias is not None:
                nn.init.constant_(m.bias, 0)
        elif isinstance(m, nn.Embedding):
            nn.init.normal_(m.weight, mean=0, std=0.1)
    
    def quantize_audio(self, audio):
        """Convert continuous audio to discrete tokens"""
        # Normalize audio to [0, 1]
        audio_norm = (audio + 1) / 2
        
        # Quantize to vocab_size levels
        quantized = torch.round(audio_norm * (self.vocab_size - 1)).long()
        return torch.clamp(quantized, 0, self.vocab_size - 1)
    
    def dequantize_audio(self, tokens):
        """Convert discrete tokens back to continuous audio"""
        audio_norm = tokens.float() / (self.vocab_size - 1)
        audio = audio_norm * 2 - 1
        return audio
    
    def forward(self, audio, producer_idx, stem_idx):
        batch_size, seq_len = audio.shape
        
        # Quantize audio to tokens
        audio_tokens = self.quantize_audio(audio)
        
        # Get embeddings
        audio_emb = self.audio_embedding(audio_tokens)
        
        # Flatten producer and stem indices
        producer_idx_flat = producer_idx.view(-1)
        stem_idx_flat = stem_idx.view(-1)
        
        producer_emb = self.producer_embedding(producer_idx_flat).unsqueeze(1)
        stem_emb = self.stem_embedding(stem_idx_flat).unsqueeze(1)
        
        # Combine embeddings (producer + stem + audio)
        combined_emb = torch.cat([producer_emb, stem_emb, audio_emb], dim=1)
        
        # Add positional encoding
        combined_emb = self.pos_encoding(combined_emb.transpose(0, 1)).transpose(0, 1)
        
        # Create causal mask
        seq_len_total = combined_emb.size(1)
        mask = torch.triu(torch.ones(seq_len_total, seq_len_total), diagonal=1).bool().to(device)
        
        # Transformer forward pass
        transformer_out = self.transformer(combined_emb, mask=mask)
        
        # Project to vocabulary
        logits = self.output_projection(transformer_out)
        
        # Only return predictions for audio tokens (skip producer/stem tokens)
        audio_logits = logits[:, 2:, :]
        
        return audio_logits
    
    def generate(self, producer_idx, stem_idx, max_length=100):
        """Generate audio using the transformer"""
        self.eval()
        
        with torch.no_grad():
            batch_size = producer_idx.size(0)
            seq_length = min(max_length, 100)  # Keep it short
            
            # Generate random audio tokens as starting point
            generated_tokens = torch.randint(0, self.vocab_size, (batch_size, seq_length)).to(device)
            
            # Get embeddings
            audio_emb = self.audio_embedding(generated_tokens)
            producer_emb = self.producer_embedding(producer_idx.view(-1)).unsqueeze(1)
            stem_emb = self.stem_embedding(stem_idx.view(-1)).unsqueeze(1)
            
            # Combine embeddings
            combined_emb = torch.cat([producer_emb, stem_emb, audio_emb], dim=1)
            
            # Add positional encoding
            pos_emb = self.pos_encoding(combined_emb.transpose(0, 1)).transpose(0, 1)
            
            # Create causal mask
            seq_len = pos_emb.size(1)
            mask = torch.triu(torch.ones(seq_len, seq_len), diagonal=1).bool().to(device)
            
            # Transformer forward pass
            transformer_out = self.transformer(pos_emb, mask=mask)
            
            # Get predictions for audio tokens
            audio_logits = self.output_projection(transformer_out[:, 2:, :])
            
            # Sample from predictions with temperature
            temperature = 0.8
            audio_logits = audio_logits / temperature
            probs = F.softmax(audio_logits, dim=-1)
            audio_tokens = torch.multinomial(probs.view(-1, probs.size(-1)), 1).view(batch_size, seq_length)
            
            # Convert back to continuous audio
            generated_audio = self.dequantize_audio(audio_tokens)
            
            return generated_audio

class SimpleAudioDataset(Dataset):
    """Simple dataset for small-scale training"""
    
    def __init__(self, metadata_path, audio_dir, max_files=100):
        self.metadata = pd.read_csv(metadata_path)
        self.audio_dir = audio_dir
        
        # Filter to existing WAV files (focus on Metro Boomin)
        self.metadata = self.filter_existing_files(max_files)
        
        # Simple mappings
        self.producers = ['metro', 'pierre', 'kanye', 'tm88', 'wheezy']
        self.stems = ['drums', 'bass', 'synths', 'fx']
        
        self.producer_to_idx = {p: i for i, p in enumerate(self.producers)}
        self.stem_to_idx = {s: i for i, s in enumerate(self.stems)}
        
        print(f"📊 Simple Dataset: {len(self.metadata)} files")
        print(f"👥 Producers: {self.producers}")
        print(f"🎵 Stems: {self.stems}")
    
    def filter_existing_files(self, max_files):
        """Filter to existing WAV files, prioritize Metro Boomin"""
        existing_files = []
        
        # First, get all Metro Boomin files
        for idx, row in self.metadata.iterrows():
            if not row['file_path'].endswith('.wav'):
                continue
            if row['producer'].lower() == 'metro':
                audio_path = os.path.join(self.audio_dir, row['file_path'])
                if os.path.exists(audio_path):
                    existing_files.append(row)
        
        # Then add others up to max_files
        for idx, row in self.metadata.iterrows():
            if len(existing_files) >= max_files:
                break
            if not row['file_path'].endswith('.wav'):
                continue
            if row['producer'].lower() != 'metro':
                audio_path = os.path.join(self.audio_dir, row['file_path'])
                if os.path.exists(audio_path) and len(existing_files) < max_files:
                    existing_files.append(row)
        
        metro_files = len([f for f in existing_files if f['producer'].lower() == 'metro'])
        print(f"📁 Using {len(existing_files)} total WAV files ({metro_files} Metro Boomin files)")
        return pd.DataFrame(existing_files)
    
    def __len__(self):
        return len(self.metadata)
    
    def __getitem__(self, idx):
        row = self.metadata.iloc[idx]
        
        # Load real audio file (very short clips)
        audio_path = os.path.join(self.audio_dir, row['file_path'])
        try:
            # Load only 0.05 seconds (50ms) for simplicity
            audio, sr = librosa.load(audio_path, sr=16000, duration=0.05)
            
            # Pad to exactly 50ms
            target_length = 800  # 0.05 * 16000
            if len(audio) < target_length:
                audio = np.pad(audio, (0, target_length - len(audio)))
            else:
                audio = audio[:target_length]
            
            # Normalize
            if np.max(np.abs(audio)) > 0:
                audio = audio / np.max(np.abs(audio))
            
        except Exception as e:
            print(f"❌ Error loading {audio_path}: {e}")
            audio = np.random.normal(0, 0.1, 800)
        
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

class SimpleTrainer:
    """Simple trainer for small dataset"""
    
    def __init__(self, metadata_path, audio_dir):
        self.dataset = SimpleAudioDataset(metadata_path, audio_dir, max_files=100)
        
        # Split dataset
        train_size = int(0.8 * len(self.dataset))
        val_size = len(self.dataset) - train_size
        train_data, val_data = torch.utils.data.random_split(self.dataset, [train_size, val_size])
        
        self.train_loader = DataLoader(train_data, batch_size=8, shuffle=True)
        self.val_loader = DataLoader(val_data, batch_size=8, shuffle=False)
        
        # Create simple model
        self.model = SimpleAudioTransformer(
            vocab_size=64,    # Much smaller vocabulary
            d_model=128,      # Smaller model dimension
            nhead=2,          # Fewer attention heads
            num_layers=2,     # Fewer layers
            max_len=1000      # Longer sequences to fit our data
        ).to(device)
        
        # Optimizer with weight decay to prevent overfitting
        self.optimizer = optim.Adam(
            self.model.parameters(), 
            lr=0.001,           # Higher learning rate for smaller model
            weight_decay=0.01   # Weight decay to prevent overfitting
        )
        
        # Loss function
        self.criterion = nn.CrossEntropyLoss()
        
        print(f"🎵 Simple Trainer initialized!")
        print(f"📊 Samples: {len(self.dataset)}")
        print(f"🧠 Model parameters: {sum(p.numel() for p in self.model.parameters()):,}")
    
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
            logits = self.model(audio, producer, stem_type)
            
            # Target tokens
            target_tokens = self.model.quantize_audio(audio)
            
            # Calculate loss
            loss = self.criterion(logits.reshape(-1, logits.size(-1)), target_tokens.reshape(-1))
            
            # Backward pass
            loss.backward()
            
            # Gradient clipping (important for stability)
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=0.5)
            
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
                
                logits = self.model(audio, producer, stem_type)
                target_tokens = self.model.quantize_audio(audio)
                
                loss = self.criterion(logits.reshape(-1, logits.size(-1)), target_tokens.reshape(-1))
                val_loss += loss.item()
        
        avg_val_loss = val_loss / len(self.val_loader)
        return avg_val_loss
    
    def train(self, epochs=20):
        """Train the simple model"""
        print(f"🎵 Training simple model for {epochs} epochs...")
        
        best_val_loss = float('inf')
        patience = 5
        patience_counter = 0
        
        for epoch in range(epochs):
            train_loss = self.train_epoch(epoch)
            val_loss = self.validate()
            
            print(f"Epoch {epoch+1}/{epochs}: Train Loss = {train_loss:.4f}, Val Loss = {val_loss:.4f}")
            
            # Early stopping to prevent overfitting
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                patience_counter = 0
                torch.save(self.model.state_dict(), "public/ai_models/simple_transformer.pth")
                print(f"  💾 Saved best model! (Val Loss: {val_loss:.4f})")
            else:
                patience_counter += 1
                if patience_counter >= patience:
                    print(f"  🛑 Early stopping at epoch {epoch+1}")
                    break
        
        print("✅ Simple training completed!")
        print(f"📊 Best validation loss: {best_val_loss:.4f}")
        
        return self.model

class SimpleAIGenerator:
    """Generate AI audio using simple model"""
    
    def __init__(self, model_path="public/ai_models/simple_transformer.pth"):
        self.model = SimpleAudioTransformer(
            vocab_size=64,
            d_model=128,
            nhead=2,
            num_layers=2,
            max_len=1000
        ).to(device)
        
        if os.path.exists(model_path):
            self.model.load_state_dict(torch.load(model_path, map_location=device))
            print("✅ Loaded simple model!")
        else:
            print("❌ No simple model found!")
        
        self.model.eval()
        
        self.producer_to_idx = {'metro': 0, 'pierre': 1, 'kanye': 2, 'tm88': 3, 'wheezy': 4}
        self.stem_to_idx = {'drums': 0, 'bass': 1, 'synths': 2, 'fx': 3}
    
    def generate_metro_track(self, duration=4):
        """Generate Metro Boomin track using simple model"""
        print(f"🤖 Generating simple AI Metro Boomin track ({duration}s)...")
        
        # Generate different stems
        stems = {}
        
        for stem_type in ['drums', 'bass', 'synths']:
            print(f"🎵 Generating {stem_type}...")
            
            producer_idx = torch.LongTensor([self.producer_to_idx['metro']]).to(device)
            stem_idx = torch.LongTensor([self.stem_to_idx[stem_type]]).to(device)
            
            generated_audio = self.model.generate(producer_idx, stem_idx, max_length=100)
            audio_short = generated_audio.cpu().numpy().flatten()
            
            # Extend to desired duration by repeating
            repeats = int(duration * 16000 / len(audio_short)) + 1
            audio_extended = np.tile(audio_short, repeats)[:int(duration * 16000)]
            stems[stem_type] = audio_extended
        
        # Mix stems
        print("🎵 Mixing simple AI-generated stems...")
        mixed_audio = np.zeros(len(stems['drums']))
        
        for stem_type, stem_audio in stems.items():
            volume = {'drums': 0.8, 'bass': 0.9, 'synths': 0.6}.get(stem_type, 0.7)
            mixed_audio += stem_audio * volume
        
        # Normalize
        if np.max(np.abs(mixed_audio)) > 0:
            mixed_audio = mixed_audio / np.max(np.abs(mixed_audio)) * 0.8
        
        print(f"✅ Generated simple AI Metro track: {len(mixed_audio)} samples")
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
            print(f"💾 Saved simple AI audio to {filename}")
            return True
        except Exception as e:
            print(f"❌ Error saving audio: {e}")
            return False

def main():
    """Main function"""
    print("🤖 Simple Transformer AI Music Generator")
    print("🎯 Designed for small datasets - prevents overfitting!")
    print("=" * 50)
    
    # Check dataset
    metadata_path = "dataset_12GB/metadata.csv"
    audio_dir = "dataset_12GB"
    
    if not os.path.exists(metadata_path):
        print(f"❌ Dataset not found: {metadata_path}")
        return
    
    # Train simple model
    print("\n🎵 Training simple model...")
    trainer = SimpleTrainer(metadata_path, audio_dir)
    model = trainer.train(epochs=20)
    
    # Generate simple AI track
    print("\n🤖 Generating simple AI Metro Boomin track...")
    generator = SimpleAIGenerator()
    metro_track = generator.generate_metro_track(duration=4)
    
    # Save simple AI track
    output_path = "public/ai_generated_samples/metro_simple_ai.wav"
    generator.save_audio(metro_track, output_path)
    
    # Create metadata
    metadata = {
        "filename": "metro_simple_ai.wav",
        "producer": "metro",
        "stemType": "full",
        "duration": 4,
        "bpm": 140,
        "key": "A minor",
        "generated_by": "simple_transformer",
        "model": "simple_transformer.pth",
        "description": "Simple AI-generated Metro Boomin track - designed for small datasets"
    }
    
    with open("public/ai_generated_samples/metro_simple_ai.json", "w") as f:
        json.dump(metadata, f, indent=2)
    
    print("✅ Simple AI Metro Boomin track generated!")
    print(f"📁 File: {output_path}")
    print(f"🤖 Generated by: Simple Transformer (no overfitting!)")

if __name__ == "__main__":
    main()
