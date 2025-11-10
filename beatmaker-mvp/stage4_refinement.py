#!/usr/bin/env python3
"""
Stage 4: Post-Processing & Sound Refinement
Polish and refine AI-generated audio using mixing and mastering techniques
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
from scipy import signal
from scipy.signal import butter, filtfilt

class AudioRefinementModel(nn.Module):
    """Neural network for audio refinement and mastering"""
    
    def __init__(self, input_dim=22050, hidden_dim=512):
        super(AudioRefinementModel, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        
        # Encoder
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, hidden_dim // 2)
        )
        
        # Refinement layers
        self.refinement = nn.Sequential(
            nn.Linear(hidden_dim // 2, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, hidden_dim)
        )
        
        # Decoder
        self.decoder = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, input_dim)
        )
        
        # Producer-specific refinement
        self.producer_embedding = nn.Embedding(5, hidden_dim // 2)  # 5 producers
        
    def forward(self, x, producer_ids):
        """
        x: (batch_size, input_dim) - raw audio
        producer_ids: (batch_size,) - producer IDs
        """
        # Encode
        encoded = self.encoder(x)  # (batch_size, hidden_dim // 2)
        
        # Add producer-specific refinement
        producer_emb = self.producer_embedding(producer_ids)  # (batch_size, hidden_dim // 2)
        encoded = encoded + producer_emb
        
        # Refine
        refined = self.refinement(encoded)  # (batch_size, hidden_dim)
        
        # Decode
        output = self.decoder(refined)  # (batch_size, input_dim)
        
        return output

class ReferenceDataset(Dataset):
    """Dataset for reference tracks for mastering"""
    
    def __init__(self, data_dir, sample_rate=22050, max_duration=30.0):
        self.data_dir = Path(data_dir)
        self.sample_rate = sample_rate
        self.max_samples = int(sample_rate * max_duration)
        self.tracks = []
        self.labels = []
        
        # Producer mapping
        self.producer_map = {
            'mike_dean': 0,
            'pierre': 1,
            'metro': 2,
            'f1lthy': 3,
            'don_cannon': 4
        }
        
        self.load_reference_tracks()
    
    def load_reference_tracks(self):
        """Load reference tracks for mastering"""
        print("🎵 Loading reference tracks...")
        
        for producer_dir in self.data_dir.iterdir():
            if not producer_dir.is_dir():
                continue
                
            producer = producer_dir.name
            producer_id = self.producer_map[producer]
            print(f"   📁 Loading {producer} reference tracks...")
            
            for wav_file in producer_dir.glob("*.wav"):
                try:
                    # Load audio
                    audio, sr = librosa.load(wav_file, sr=self.sample_rate, duration=30.0)
                    
                    # Ensure consistent length
                    if len(audio) > self.max_samples:
                        audio = audio[:self.max_samples]
                    elif len(audio) < self.max_samples:
                        audio = np.pad(audio, (0, self.max_samples - len(audio)), mode='constant')
                    
                    # Normalize
                    if np.max(np.abs(audio)) > 0:
                        audio = audio / np.max(np.abs(audio))
                    
                    # Split into 1-second segments for training
                    segment_length = 22050  # 1 second
                    for i in range(0, len(audio) - segment_length + 1, segment_length):
                        segment = audio[i:i + segment_length]
                        
                        self.tracks.append(segment)
                        self.labels.append({
                            'producer': producer,
                            'producer_id': producer_id,
                            'filename': wav_file.name
                        })
                    
                except Exception as e:
                    print(f"   ⚠️ Error loading {wav_file}: {e}")
                    continue
        
        print(f"   ✅ Loaded {len(self.tracks)} reference segments")
    
    def __len__(self):
        return len(self.tracks)
    
    def __getitem__(self, idx):
        track = torch.FloatTensor(self.tracks[idx])
        label = self.labels[idx]
        return track, label['producer_id']

def apply_audio_effects(audio, producer_id):
    """Apply producer-specific audio effects"""
    # Producer-specific EQ and effects
    if producer_id == 0:  # Mike Dean
        # Dark, atmospheric sound
        audio = apply_low_pass_filter(audio, cutoff=8000)
        audio = apply_compression(audio, ratio=3.0)
    elif producer_id == 1:  # Pierre
        # Bright, punchy sound
        audio = apply_high_pass_filter(audio, cutoff=100)
        audio = apply_compression(audio, ratio=2.0)
    elif producer_id == 2:  # Metro
        # Heavy, bass-focused
        audio = apply_bass_boost(audio, gain=3.0)
        audio = apply_compression(audio, ratio=4.0)
    elif producer_id == 3:  # F1lthy
        # Aggressive, distorted
        audio = apply_distortion(audio, drive=0.3)
        audio = apply_compression(audio, ratio=5.0)
    elif producer_id == 4:  # Don Cannon
        # Clean, professional
        audio = apply_compression(audio, ratio=2.5)
        audio = apply_limiter(audio, threshold=0.8)
    
    return audio

def apply_low_pass_filter(audio, cutoff=8000, sample_rate=22050):
    """Apply low-pass filter"""
    nyquist = sample_rate / 2
    normal_cutoff = cutoff / nyquist
    b, a = butter(4, normal_cutoff, btype='low', analog=False)
    return filtfilt(b, a, audio)

def apply_high_pass_filter(audio, cutoff=100, sample_rate=22050):
    """Apply high-pass filter"""
    nyquist = sample_rate / 2
    normal_cutoff = cutoff / nyquist
    b, a = butter(4, normal_cutoff, btype='high', analog=False)
    return filtfilt(b, a, audio)

def apply_bass_boost(audio, gain=3.0, sample_rate=22050):
    """Apply bass boost"""
    # Simple bass boost using low-pass filter and gain
    nyquist = sample_rate / 2
    normal_cutoff = 200 / nyquist
    b, a = butter(2, normal_cutoff, btype='low', analog=False)
    bass = filtfilt(b, a, audio)
    return audio + gain * bass

def apply_compression(audio, ratio=3.0, threshold=0.5):
    """Apply simple compression"""
    # Simple compression algorithm
    compressed = np.copy(audio)
    above_threshold = np.abs(audio) > threshold
    compressed[above_threshold] = np.sign(audio[above_threshold]) * (
        threshold + (np.abs(audio[above_threshold]) - threshold) / ratio
    )
    return compressed

def apply_distortion(audio, drive=0.3):
    """Apply distortion"""
    # Simple distortion using tanh
    return np.tanh(audio * (1 + drive))

def apply_limiter(audio, threshold=0.8):
    """Apply limiter"""
    # Simple limiter
    limited = np.copy(audio)
    limited[np.abs(audio) > threshold] = np.sign(audio[np.abs(audio) > threshold]) * threshold
    return limited

def train_stage4_refinement():
    """Train Stage 4 Refinement model"""
    print("🎵 Stage 4: Training Audio Refinement Model")
    print("=" * 60)
    
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"🔧 Using device: {device}")
    
    # Create dataset
    dataset = ReferenceDataset('stage4_reference')
    dataloader = DataLoader(dataset, batch_size=32, shuffle=True, num_workers=0)
    
    print(f"📊 Dataset size: {len(dataset)} reference segments")
    
    # Create model
    model = AudioRefinementModel(input_dim=22050, hidden_dim=512).to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.0001)
    criterion = nn.MSELoss()
    
    print(f"🧠 Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Training loop
    model.train()
    num_epochs = 20
    
    for epoch in range(num_epochs):
        total_loss = 0
        
        pbar = tqdm(dataloader, desc=f"Epoch {epoch+1}/{num_epochs}")
        
        for batch_idx, (tracks, producer_ids) in enumerate(pbar):
            tracks = tracks.to(device)
            producer_ids = producer_ids.to(device)
            
            optimizer.zero_grad()
            
            # Forward pass
            refined_tracks = model(tracks, producer_ids)
            
            # Calculate loss
            loss = criterion(refined_tracks, tracks)
            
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
            checkpoint_path = f'stage4_refinement_checkpoint_epoch_{epoch+1}.pth'
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'loss': avg_loss,
            }, checkpoint_path)
            print(f"💾 Saved checkpoint: {checkpoint_path}")
    
    # Save final model
    final_model_path = 'stage4_refinement_final.pth'
    torch.save({
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'input_dim': 22050,
        'hidden_dim': 512
    }, final_model_path)
    
    print(f"✅ Stage 4 Refinement training completed!")
    print(f"💾 Final model saved: {final_model_path}")
    
    return model

def refine_audio(model, audio, producer_id, device='cpu'):
    """Refine audio using trained model and effects"""
    model.eval()
    
    with torch.no_grad():
        # Ensure audio is 1 second
        if len(audio) > 22050:
            audio = audio[:22050]
        elif len(audio) < 22050:
            audio = np.pad(audio, (0, 22050 - len(audio)), mode='constant')
        
        # Convert to tensor
        audio_tensor = torch.FloatTensor(audio).unsqueeze(0).to(device)
        producer_tensor = torch.tensor([producer_id]).to(device)
        
        # Apply neural refinement
        refined_tensor = model(audio_tensor, producer_tensor)
        refined_audio = refined_tensor[0].cpu().numpy()
        
        # Apply producer-specific effects
        refined_audio = apply_audio_effects(refined_audio, producer_id)
        
        # Normalize
        if np.max(np.abs(refined_audio)) > 0:
            refined_audio = refined_audio / np.max(np.abs(refined_audio))
        
        return refined_audio

def test_stage4_refinement():
    """Test the trained refinement model"""
    print("\n🧪 Testing Stage 4 Refinement Model")
    print("=" * 60)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # Load model
    checkpoint = torch.load('stage4_refinement_final.pth', map_location=device)
    model = AudioRefinementModel(
        input_dim=checkpoint['input_dim'],
        hidden_dim=checkpoint['hidden_dim']
    ).to(device)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    
    print("✅ Model loaded successfully")
    
    # Refine generated samples from previous stages
    producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
    producer_ids = [0, 1, 2, 3, 4]
    
    os.makedirs('refined_output', exist_ok=True)
    
    # Refine samples from Stage 1
    print("\n🎵 Refining Stage 1 samples...")
    for producer, producer_id in zip(producers, producer_ids):
        sample_dir = f'generated_samples/{producer}/drums'
        if os.path.exists(sample_dir):
            for sample_file in os.listdir(sample_dir):
                if sample_file.endswith('.wav'):
                    sample_path = os.path.join(sample_dir, sample_file)
                    audio, sr = librosa.load(sample_path, sr=22050)
                    
                    refined_audio = refine_audio(model, audio, producer_id, device)
                    
                    output_path = f'refined_output/{producer}_refined_{sample_file}'
                    sf.write(output_path, refined_audio, 22050)
                    print(f"   🎵 Refined: {output_path}")
    
    # Refine loops from Stage 2
    print("\n🎵 Refining Stage 2 loops...")
    for producer, producer_id in zip(producers, producer_ids):
        loop_file = f'generated_loops/{producer}_loop_000.wav'
        if os.path.exists(loop_file):
            audio, sr = librosa.load(loop_file, sr=22050)
            
            # Split into 1-second segments and refine each
            refined_segments = []
            for i in range(0, len(audio), 22050):
                segment = audio[i:i + 22050]
                if len(segment) == 22050:
                    refined_segment = refine_audio(model, segment, producer_id, device)
                    refined_segments.append(refined_segment)
            
            if refined_segments:
                refined_loop = np.concatenate(refined_segments)
                output_path = f'refined_output/{producer}_refined_loop.wav'
                sf.write(output_path, refined_loop, 22050)
                print(f"   🎵 Refined: {output_path}")
    
    # Refine songs from Stage 3
    print("\n🎵 Refining Stage 3 songs...")
    for producer, producer_id in zip(producers, producer_ids):
        song_file = f'generated_songs/{producer}_song.wav'
        if os.path.exists(song_file):
            audio, sr = librosa.load(song_file, sr=22050)
            
            # Split into 1-second segments and refine each
            refined_segments = []
            for i in range(0, len(audio), 22050):
                segment = audio[i:i + 22050]
                if len(segment) == 22050:
                    refined_segment = refine_audio(model, segment, producer_id, device)
                    refined_segments.append(refined_segment)
            
            if refined_segments:
                refined_song = np.concatenate(refined_segments)
                output_path = f'refined_output/{producer}_refined_song.wav'
                sf.write(output_path, refined_song, 22050)
                print(f"   🎵 Refined: {output_path}")
    
    print("\n✅ Audio refinement completed!")

def main():
    print("🎵 Stage 4: Post-Processing & Sound Refinement")
    print("=" * 80)
    print("🎯 Goal: Polish and refine AI-generated audio")
    print("🧠 Model: Neural refinement + Audio effects")
    print("📊 Input: Raw AI-generated audio")
    print("📊 Output: Polished, mastered audio")
    print()
    
    # Train the refinement model
    model = train_stage4_refinement()
    
    # Test the refinement model
    test_stage4_refinement()
    
    print("\n" + "=" * 80)
    print("✅ Stage 4 completed!")
    print("🎵 Audio refinement and mastering completed")
    print("🧠 Ready for Pipeline Integration")

if __name__ == "__main__":
    main()


