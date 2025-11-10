#!/usr/bin/env python3
"""
Stage 3: Arrangement & Song Structure (High-Level Composition)
Hierarchical model for learning how to structure full instrumental songs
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

class SectionEncoder(nn.Module):
    """Encoder for individual song sections (intro, verse, chorus, etc.)"""
    
    def __init__(self, input_dim=22050, hidden_dim=512, output_dim=256):
        super(SectionEncoder, self).__init__()
        
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, output_dim)
        )
    
    def forward(self, x):
        return self.encoder(x)

class ArrangementModel(nn.Module):
    """Hierarchical model for song arrangement and structure"""
    
    def __init__(self, section_dim=256, hidden_dim=512, num_sections=4):
        super(ArrangementModel, self).__init__()
        
        self.section_dim = section_dim
        self.hidden_dim = hidden_dim
        self.num_sections = num_sections
        
        # Section encoder
        self.section_encoder = SectionEncoder(output_dim=section_dim)
        
        # Producer embedding
        self.producer_embedding = nn.Embedding(5, section_dim)  # 5 producers
        
        # Section type embedding
        self.section_type_embedding = nn.Embedding(4, section_dim)  # intro, verse, chorus, outro
        
        # LSTM for temporal modeling
        self.lstm = nn.LSTM(
            input_size=section_dim * 2,  # section + producer + section_type
            hidden_size=hidden_dim,
            num_layers=2,
            batch_first=True,
            dropout=0.2
        )
        
        # Attention mechanism
        self.attention = nn.MultiheadAttention(
            embed_dim=hidden_dim,
            num_heads=8,
            dropout=0.1,
            batch_first=True
        )
        
        # Section decoder
        self.section_decoder = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, section_dim)
        )
        
        # Full song decoder
        self.song_decoder = nn.Sequential(
            nn.Linear(section_dim * num_sections, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, 22050)  # 1 second output
        )
    
    def forward(self, sections, producer_ids, section_types):
        """
        sections: (batch_size, num_sections, section_dim) - encoded sections
        producer_ids: (batch_size,) - producer IDs
        section_types: (batch_size, num_sections) - section type IDs
        """
        batch_size, num_sections, _ = sections.shape
        
        # Add producer and section type embeddings
        producer_emb = self.producer_embedding(producer_ids)  # (batch_size, section_dim)
        producer_emb = producer_emb.unsqueeze(1).expand(-1, num_sections, -1)  # (batch_size, num_sections, section_dim)
        
        section_type_emb = self.section_type_embedding(section_types)  # (batch_size, num_sections, section_dim)
        
        # Combine embeddings
        combined = torch.cat([sections, producer_emb + section_type_emb], dim=-1)  # (batch_size, num_sections, section_dim * 2)
        
        # LSTM processing
        lstm_out, _ = self.lstm(combined)  # (batch_size, num_sections, hidden_dim)
        
        # Self-attention
        attended, _ = self.attention(lstm_out, lstm_out, lstm_out)  # (batch_size, num_sections, hidden_dim)
        
        # Decode sections
        decoded_sections = self.section_decoder(attended)  # (batch_size, num_sections, section_dim)
        
        # Generate full song by concatenating and processing sections
        song_features = decoded_sections.view(batch_size, -1)  # (batch_size, num_sections * section_dim)
        
        # Pad or truncate to fixed size
        target_size = self.num_sections * self.section_dim
        if song_features.size(1) < target_size:
            padding = torch.zeros(batch_size, target_size - song_features.size(1)).to(song_features.device)
            song_features = torch.cat([song_features, padding], dim=1)
        elif song_features.size(1) > target_size:
            song_features = song_features[:, :target_size]
        
        # Decode to audio
        song_audio = self.song_decoder(song_features)  # (batch_size, 22050)
        
        return song_audio, decoded_sections

class SongDataset(Dataset):
    """Dataset for full songs with sections"""
    
    def __init__(self, data_dir, sample_rate=22050, section_duration=1.0):
        self.data_dir = Path(data_dir)
        self.sample_rate = sample_rate
        self.section_samples = int(sample_rate * section_duration)
        self.songs = []
        self.labels = []
        
        # Producer mapping
        self.producer_map = {
            'mike_dean': 0,
            'pierre': 1,
            'metro': 2,
            'f1lthy': 3,
            'don_cannon': 4
        }
        
        # Section type mapping
        self.section_map = {
            'intro': 0,
            'verse': 1,
            'chorus': 2,
            'outro': 3
        }
        
        self.load_songs()
    
    def load_songs(self):
        """Load full songs and split into sections"""
        print("🎵 Loading full songs...")
        
        for producer_dir in self.data_dir.iterdir():
            if not producer_dir.is_dir():
                continue
                
            producer = producer_dir.name
            producer_id = self.producer_map[producer]
            print(f"   📁 Loading {producer} songs...")
            
            # Look in full_beats subdirectory
            full_beats_dir = producer_dir / "full_beats"
            if full_beats_dir.exists():
                for song_file in full_beats_dir.glob("*.wav"):
                    try:
                        # Load full song
                        audio, sr = librosa.load(song_file, sr=self.sample_rate)
                        
                        # Split into sections
                        sections = []
                        section_types = []
                        
                        # Simple section splitting (in real implementation, this would be more sophisticated)
                        num_sections = min(4, len(audio) // self.section_samples)
                        
                        for i in range(num_sections):
                            start = i * self.section_samples
                            end = start + self.section_samples
                            
                            if end <= len(audio):
                                section = audio[start:end]
                            else:
                                # Pad last section
                                section = np.pad(audio[start:], (0, self.section_samples - len(audio[start:])), mode='constant')
                            
                            # Normalize
                            if np.max(np.abs(section)) > 0:
                                section = section / np.max(np.abs(section))
                            
                            sections.append(section)
                            
                            # Assign section type based on position
                            if i == 0:
                                section_type = 0  # intro
                            elif i == num_sections - 1:
                                section_type = 3  # outro
                            elif i % 2 == 1:
                                section_type = 1  # verse
                            else:
                                section_type = 2  # chorus
                            
                            section_types.append(section_type)
                        
                        # Pad to 4 sections if needed
                        while len(sections) < 4:
                            sections.append(np.zeros(self.section_samples))
                            section_types.append(1)  # verse
                        
                        # Truncate to 4 sections if too many
                        sections = sections[:4]
                        section_types = section_types[:4]
                        
                        self.songs.append({
                            'sections': np.array(sections),
                            'producer_id': producer_id,
                            'section_types': np.array(section_types),
                            'filename': song_file.name
                        })
                        
                    except Exception as e:
                        print(f"   ⚠️ Error loading {song_file}: {e}")
                        continue
        
        print(f"   ✅ Loaded {len(self.songs)} songs")
    
    def __len__(self):
        return len(self.songs)
    
    def __getitem__(self, idx):
        song_data = self.songs[idx]
        
        # Encode sections
        section_encoder = SectionEncoder()
        encoded_sections = []
        
        for section in song_data['sections']:
            with torch.no_grad():
                encoded = section_encoder(torch.FloatTensor(section))
                encoded_sections.append(encoded)
        
        encoded_sections = torch.stack(encoded_sections)  # (4, section_dim)
        
        return {
            'sections': encoded_sections,
            'producer_id': song_data['producer_id'],
            'section_types': song_data['section_types'],
            'original_audio': song_data['sections']
        }

def train_stage3_arrangement():
    """Train Stage 3 Arrangement model"""
    print("🎵 Stage 3: Training Arrangement Model")
    print("=" * 60)
    
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"🔧 Using device: {device}")
    
    # Create dataset
    dataset = SongDataset('stage3_songs')
    dataloader = DataLoader(dataset, batch_size=8, shuffle=True, num_workers=0)
    
    print(f"📊 Dataset size: {len(dataset)} songs")
    
    # Create model
    model = ArrangementModel(
        section_dim=256,
        hidden_dim=512,
        num_sections=4
    ).to(device)
    
    optimizer = optim.Adam(model.parameters(), lr=0.0001)
    criterion = nn.MSELoss()
    
    print(f"🧠 Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Training loop
    model.train()
    num_epochs = 20
    
    for epoch in range(num_epochs):
        total_loss = 0
        
        pbar = tqdm(dataloader, desc=f"Epoch {epoch+1}/{num_epochs}")
        
        for batch_idx, batch in enumerate(pbar):
            sections = batch['sections'].to(device)
            producer_ids = batch['producer_id'].to(device)
            section_types = batch['section_types'].to(device)
            original_audio = batch['original_audio'].to(device)
            
            optimizer.zero_grad()
            
            # Forward pass
            generated_audio, decoded_sections = model(sections, producer_ids, section_types)
            
            # Calculate loss
            # Use a representative section from original audio
            target_audio = original_audio[:, 0, :22050]  # First section, truncated to 1 second
            loss = criterion(generated_audio, target_audio)
            
            # Backward pass
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            
            # Update progress bar
            pbar.set_postfix({'Loss': f'{loss.item():.4f}'})
        
        # Print epoch summary
        avg_loss = total_loss / len(dataloader)
        print(f"Epoch {epoch+1}: Loss={avg_loss:.4f}")
        
        # Save checkpoint every 5 epochs
        if (epoch + 1) % 5 == 0:
            checkpoint_path = f'stage3_arrangement_checkpoint_epoch_{epoch+1}.pth'
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'loss': avg_loss,
            }, checkpoint_path)
            print(f"💾 Saved checkpoint: {checkpoint_path}")
    
    # Save final model
    final_model_path = 'stage3_arrangement_final.pth'
    torch.save({
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'section_dim': 256,
        'hidden_dim': 512,
        'num_sections': 4
    }, final_model_path)
    
    print(f"✅ Stage 3 Arrangement training completed!")
    print(f"💾 Final model saved: {final_model_path}")
    
    return model

def generate_song(model, producer_id, device='cpu'):
    """Generate a full song using trained arrangement model"""
    model.eval()
    
    with torch.no_grad():
        # Create random sections
        section_encoder = SectionEncoder().to(device)
        sections = []
        
        for i in range(4):
            # Generate random section
            random_section = torch.randn(22050).to(device)
            encoded_section = section_encoder(random_section)
            sections.append(encoded_section)
        
        sections = torch.stack(sections).unsqueeze(0)  # (1, 4, section_dim)
        
        # Define section types
        section_types = torch.tensor([[0, 1, 2, 3]]).to(device)  # intro, verse, chorus, outro
        producer_tensor = torch.tensor([producer_id]).to(device)
        
        # Generate song
        generated_audio, _ = model(sections, producer_tensor, section_types)
        
        # Convert to numpy
        song_audio = generated_audio[0].cpu().numpy()
        
        # Normalize
        if np.max(np.abs(song_audio)) > 0:
            song_audio = song_audio / np.max(np.abs(song_audio))
        
        return song_audio

def test_stage3_arrangement():
    """Test the trained arrangement model"""
    print("\n🧪 Testing Stage 3 Arrangement Model")
    print("=" * 60)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # Load model
    checkpoint = torch.load('stage3_arrangement_final.pth', map_location=device)
    model = ArrangementModel(
        section_dim=checkpoint['section_dim'],
        hidden_dim=checkpoint['hidden_dim'],
        num_sections=checkpoint['num_sections']
    ).to(device)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    
    print("✅ Model loaded successfully")
    
    # Generate songs for each producer
    producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
    producer_ids = [0, 1, 2, 3, 4]
    
    os.makedirs('generated_songs', exist_ok=True)
    
    for producer, producer_id in zip(producers, producer_ids):
        print(f"\n🎵 Generating song for {producer.upper()}")
        
        # Generate song
        song_audio = generate_song(model, producer_id, device)
        
        # Save as WAV
        filename = f'generated_songs/{producer}_song.wav'
        sf.write(filename, song_audio, 22050)
        print(f"   🎵 Generated: {filename}")
    
    print("\n✅ Song generation completed!")

def main():
    print("🎵 Stage 3: Arrangement & Song Structure")
    print("=" * 80)
    print("🎯 Goal: Learn how to structure full instrumental songs")
    print("🧠 Model: Hierarchical LSTM + Attention")
    print("📊 Input: Full songs with sections (intro, verse, chorus, outro)")
    print("📊 Output: Generated full instrumental songs")
    print()
    
    # Train the arrangement model
    model = train_stage3_arrangement()
    
    # Test the arrangement model
    test_stage3_arrangement()
    
    print("\n" + "=" * 80)
    print("✅ Stage 3 completed!")
    print("🎵 Hierarchical model learned song arrangement and structure")
    print("🧠 Ready for Stage 4: Post-processing & Sound Refinement")

if __name__ == "__main__":
    main()
