#!/usr/bin/env python3
"""
Stage 2: Pattern & Sequence Learning (Mid-Level Musical Structure)
Transformer model for learning how instruments interact in short loops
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
import math

class PositionalEncoding(nn.Module):
    """Positional encoding for transformer"""
    
    def __init__(self, d_model, max_len=5000):
        super(PositionalEncoding, self).__init__()
        
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        pe = pe.unsqueeze(0).transpose(0, 1)
        
        self.register_buffer('pe', pe)
    
    def forward(self, x):
        return x + self.pe[:x.size(0), :]

class PatternTransformer(nn.Module):
    """Transformer for learning musical patterns and sequences"""
    
    def __init__(self, input_dim=44100, d_model=256, nhead=8, num_layers=6, max_len=1000):
        super(PatternTransformer, self).__init__()
        
        self.input_dim = input_dim
        self.d_model = d_model
        self.max_len = max_len
        
        # Input projection
        self.input_projection = nn.Linear(input_dim, d_model)
        
        # Positional encoding
        self.pos_encoding = PositionalEncoding(d_model, max_len)
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=512,
            dropout=0.1,
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        # Output projection
        self.output_projection = nn.Linear(d_model, input_dim)
        
        # Producer embedding
        self.producer_embedding = nn.Embedding(5, d_model)  # 5 producers
        
    def forward(self, x, producer_ids):
        """
        x: (batch_size, seq_len, input_dim) - audio sequences
        producer_ids: (batch_size,) - producer IDs
        """
        batch_size, seq_len, _ = x.shape
        
        # Project input to model dimension
        x = self.input_projection(x)  # (batch_size, seq_len, d_model)
        
        # Add producer embedding
        producer_emb = self.producer_embedding(producer_ids)  # (batch_size, d_model)
        producer_emb = producer_emb.unsqueeze(1).expand(-1, seq_len, -1)  # (batch_size, seq_len, d_model)
        x = x + producer_emb
        
        # Add positional encoding
        x = x.transpose(0, 1)  # (seq_len, batch_size, d_model)
        x = self.pos_encoding(x)
        x = x.transpose(0, 1)  # (batch_size, seq_len, d_model)
        
        # Transformer encoding
        encoded = self.transformer(x)  # (batch_size, seq_len, d_model)
        
        # Project back to audio dimension
        output = self.output_projection(encoded)  # (batch_size, seq_len, input_dim)
        
        return output

class LoopDataset(Dataset):
    """Dataset for short beat loops"""
    
    def __init__(self, data_dir, sample_rate=22050, max_duration=4.0):
        self.data_dir = Path(data_dir)
        self.sample_rate = sample_rate
        self.max_samples = int(sample_rate * max_duration)
        self.loops = []
        self.labels = []
        
        # Producer mapping
        self.producer_map = {
            'mike_dean': 0,
            'pierre': 1,
            'metro': 2,
            'f1lthy': 3,
            'don_cannon': 4
        }
        
        self.load_loops()
    
    def load_loops(self):
        """Load all beat loops from directory structure"""
        print("🎵 Loading beat loops...")
        
        for producer_dir in self.data_dir.iterdir():
            if not producer_dir.is_dir():
                continue
                
            producer = producer_dir.name
            producer_id = self.producer_map[producer]
            print(f"   📁 Loading {producer} loops...")
            
            for loop_type_dir in producer_dir.iterdir():
                if not loop_type_dir.is_dir():
                    continue
                    
                loop_type = loop_type_dir.name
                
                for wav_file in loop_type_dir.glob("*.wav"):
                    try:
                        # Load audio
                        audio, sr = librosa.load(wav_file, sr=self.sample_rate, duration=4.0)
                        
                        # Ensure consistent length
                        if len(audio) > self.max_samples:
                            audio = audio[:self.max_samples]
                        elif len(audio) < self.max_samples:
                            audio = np.pad(audio, (0, self.max_samples - len(audio)), mode='constant')
                        
                        # Normalize
                        if np.max(np.abs(audio)) > 0:
                            audio = audio / np.max(np.abs(audio))
                        
                        # Create sequence of overlapping windows
                        window_size = 22050  # 1 second windows
                        hop_size = 11025    # 0.5 second hop
                        
                        windows = []
                        for i in range(0, len(audio) - window_size + 1, hop_size):
                            window = audio[i:i + window_size]
                            windows.append(window)
                        
                        if len(windows) > 0:
                            # Pad or truncate to fixed sequence length
                            max_windows = 3  # 3 windows = 1.5 seconds of context
                            if len(windows) > max_windows:
                                windows = windows[:max_windows]
                            else:
                                while len(windows) < max_windows:
                                    windows.append(np.zeros(window_size))
                            
                            sequence = np.stack(windows)  # (seq_len, window_size)
                            
                            self.loops.append(sequence)
                            self.labels.append({
                                'producer': producer,
                                'producer_id': producer_id,
                                'loop_type': loop_type,
                                'filename': wav_file.name
                            })
                        
                    except Exception as e:
                        print(f"   ⚠️ Error loading {wav_file}: {e}")
                        continue
        
        print(f"   ✅ Loaded {len(self.loops)} loop sequences")
    
    def __len__(self):
        return len(self.loops)
    
    def __getitem__(self, idx):
        sequence = torch.FloatTensor(self.loops[idx])
        label = self.labels[idx]
        return sequence, label['producer_id']

def train_stage2_transformer():
    """Train Stage 2 Transformer model"""
    print("🎵 Stage 2: Training Pattern Transformer")
    print("=" * 60)
    
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"🔧 Using device: {device}")
    
    # Create dataset
    dataset = LoopDataset('stage2_loops')
    dataloader = DataLoader(dataset, batch_size=16, shuffle=True, num_workers=0)
    
    print(f"📊 Dataset size: {len(dataset)} loop sequences")
    
    # Create model
    model = PatternTransformer(
        input_dim=22050,  # 1 second windows
        d_model=256,
        nhead=8,
        num_layers=6,
        max_len=10
    ).to(device)
    
    optimizer = optim.Adam(model.parameters(), lr=0.0001)
    criterion = nn.MSELoss()
    
    print(f"🧠 Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Training loop
    model.train()
    num_epochs = 30
    
    for epoch in range(num_epochs):
        total_loss = 0
        
        pbar = tqdm(dataloader, desc=f"Epoch {epoch+1}/{num_epochs}")
        
        for batch_idx, (sequences, producer_ids) in enumerate(pbar):
            sequences = sequences.to(device)
            producer_ids = producer_ids.to(device)
            
            optimizer.zero_grad()
            
            # Forward pass
            output = model(sequences, producer_ids)
            
            # Calculate loss (reconstruction)
            loss = criterion(output, sequences)
            
            # Backward pass
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            
            # Update progress bar
            pbar.set_postfix({'Loss': f'{loss.item():.4f}'})
        
        # Print epoch summary
        avg_loss = total_loss / len(dataloader)
        print(f"Epoch {epoch+1}: Loss={avg_loss:.4f}")
        
        # Save checkpoint every 10 epochs
        if (epoch + 1) % 10 == 0:
            checkpoint_path = f'stage2_transformer_checkpoint_epoch_{epoch+1}.pth'
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'loss': avg_loss,
            }, checkpoint_path)
            print(f"💾 Saved checkpoint: {checkpoint_path}")
    
    # Save final model
    final_model_path = 'stage2_transformer_final.pth'
    torch.save({
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'input_dim': 22050,
        'd_model': 256,
        'nhead': 8,
        'num_layers': 6,
        'max_len': 10
    }, final_model_path)
    
    print(f"✅ Stage 2 Transformer training completed!")
    print(f"💾 Final model saved: {final_model_path}")
    
    return model

def generate_loop(model, producer_id, device='cpu'):
    """Generate a new loop using trained transformer"""
    model.eval()
    
    with torch.no_grad():
        # Start with random sequence
        seq_len = 3
        window_size = 22050
        
        # Generate initial sequence
        sequence = torch.randn(1, seq_len, window_size).to(device)
        producer_tensor = torch.tensor([producer_id]).to(device)
        
        # Generate loop
        generated = model(sequence, producer_tensor)
        
        # Convert to numpy and concatenate windows
        generated_audio = generated[0].cpu().numpy()  # (seq_len, window_size)
        
        # Overlap-add the windows
        hop_size = 11025
        output_length = (seq_len - 1) * hop_size + window_size
        output_audio = np.zeros(output_length)
        
        for i, window in enumerate(generated_audio):
            start = i * hop_size
            end = start + window_size
            output_audio[start:end] += window
        
        # Normalize
        if np.max(np.abs(output_audio)) > 0:
            output_audio = output_audio / np.max(np.abs(output_audio))
        
        return output_audio

def test_stage2_transformer():
    """Test the trained transformer model"""
    print("\n🧪 Testing Stage 2 Transformer")
    print("=" * 60)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # Load model
    checkpoint = torch.load('stage2_transformer_final.pth', map_location=device)
    model = PatternTransformer(
        input_dim=checkpoint['input_dim'],
        d_model=checkpoint['d_model'],
        nhead=checkpoint['nhead'],
        num_layers=checkpoint['num_layers'],
        max_len=checkpoint['max_len']
    ).to(device)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    
    print("✅ Model loaded successfully")
    
    # Generate loops for each producer
    producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
    producer_ids = [0, 1, 2, 3, 4]
    
    os.makedirs('generated_loops', exist_ok=True)
    
    for producer, producer_id in zip(producers, producer_ids):
        print(f"\n🎵 Generating loops for {producer.upper()}")
        
        # Generate 3 loops
        for i in range(3):
            loop_audio = generate_loop(model, producer_id, device)
            
            # Save as WAV
            filename = f'generated_loops/{producer}_loop_{i:03d}.wav'
            sf.write(filename, loop_audio, 22050)
            print(f"   🎵 Generated: {filename}")
    
    print("\n✅ Loop generation completed!")

def main():
    print("🎵 Stage 2: Pattern & Sequence Learning")
    print("=" * 80)
    print("🎯 Goal: Learn how instruments interact in short loops")
    print("🧠 Model: Transformer")
    print("📊 Input: Short beat loops (1-4 bars)")
    print("📊 Output: Generated musical patterns")
    print()
    
    # Train the transformer
    model = train_stage2_transformer()
    
    # Test the transformer
    test_stage2_transformer()
    
    print("\n" + "=" * 80)
    print("✅ Stage 2 completed!")
    print("🎵 Transformer learned musical patterns and sequences")
    print("🧠 Ready for Stage 3: Arrangement & Song Structure")

if __name__ == "__main__":
    main()


