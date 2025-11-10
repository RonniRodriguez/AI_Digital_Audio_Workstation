#!/usr/bin/env python3
"""
Generate Metro Boomin AI Beats
Uses the trained stem-based AI to generate actual audio beats
"""

import os
import numpy as np
import torch
import torch.nn as nn
import soundfile as sf
import json
from scipy import signal
import warnings
warnings.filterwarnings('ignore')

# Use CPU for compatibility
device = torch.device("cpu")
print(f"🔧 Using device: {device}")

class MetroBoominArrangementModel(nn.Module):
    """Model for learning Metro Boomin arrangement patterns"""
    
    def __init__(self, n_producers=5, n_features=36):
        super().__init__()
        
        self.n_producers = n_producers
        self.n_features = n_features
        
        # Feature encoder
        self.feature_encoder = nn.Sequential(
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
        
        # Arrangement predictor
        self.arrangement_predictor = nn.Sequential(
            nn.Linear(32 + 16, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, 32)  # 32 features for arrangement
        )
        
        # Style predictor
        self.style_predictor = nn.Sequential(
            nn.Linear(32 + 16, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, 4)  # 4 style features: tempo, key, energy, complexity
        )
    
    def forward(self, features, producer_id):
        # Encode features
        encoded_features = self.feature_encoder(features)
        
        # Get producer embedding
        producer_emb = self.producer_embedding(producer_id.squeeze())
        
        # Ensure same dimensions
        if producer_emb.dim() == 1:
            producer_emb = producer_emb.unsqueeze(0)
        
        # Combine features and producer embedding
        combined = torch.cat([encoded_features, producer_emb], dim=1)
        
        # Predict arrangement and style
        arrangement = self.arrangement_predictor(combined)
        style = self.style_predictor(combined)
        
        return arrangement, style

def load_trained_model():
    """Load the trained Metro Boomin model"""
    print("📂 Loading trained Metro Boomin arrangement model...")
    
    checkpoint = torch.load('metro_boomin_arrangement_model.pth', map_location=device)
    n_producers = checkpoint['n_producers']
    producer_map = checkpoint['producer_map']
    
    model = MetroBoominArrangementModel(n_producers=n_producers).to(device)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    
    print(f"✅ Model loaded with {n_producers} producers")
    return model, producer_map

def generate_metro_beat(model, producer_map, duration=120):
    """Generate a Metro Boomin beat using the trained AI"""
    print(f"\n🎵 Generating Metro Boomin Beat ({duration}s)")
    print("=" * 60)
    
    # Get Metro Boomin ID
    metro_id = producer_map["metro"]
    
    # Generate arrangement using AI
    with torch.no_grad():
        # Create input features
        input_features = torch.randn(1, 36).to(device)
        producer_tensor = torch.LongTensor([metro_id]).to(device)
        
        arrangement, style = model(input_features, producer_tensor)
        
        # Extract arrangement patterns
        drums_pattern = arrangement[0][:8].cpu().numpy()
        bass_pattern = arrangement[0][8:16].cpu().numpy()
        melody_pattern = arrangement[0][16:24].cpu().numpy()
        fx_pattern = arrangement[0][24:32].cpu().numpy()
        
        # Extract style features
        tempo = int(120 + (style[0][0].item() * 40))  # 120-160 BPM
        key = int(style[0][1].item() * 12)  # 0-11 (C to B)
        energy = style[0][2].item()
        complexity = style[0][3].item()
        
        print(f"🎯 AI-Generated Arrangement:")
        print(f"  • Drums: {drums_pattern}")
        print(f"  • Bass: {bass_pattern}")
        print(f"  • Melody: {melody_pattern}")
        print(f"  • FX: {fx_pattern}")
        
        print(f"🎨 AI-Generated Style:")
        print(f"  • Tempo: {tempo} BPM")
        print(f"  • Key: {key}")
        print(f"  • Energy: {energy:.3f}")
        print(f"  • Complexity: {complexity:.3f}")
    
    # Generate audio based on AI arrangement
    sample_rate = 44100
    beat_duration = 60.0 / tempo * 4  # 4 beats per bar
    total_samples = int(sample_rate * duration)
    
    # Create audio tracks
    drums_track = np.zeros(total_samples)
    bass_track = np.zeros(total_samples)
    melody_track = np.zeros(total_samples)
    fx_track = np.zeros(total_samples)
    
    # Generate each track based on AI patterns
    for i in range(int(duration / beat_duration)):
        beat_start = int(i * beat_duration * sample_rate)
        beat_end = int((i + 1) * beat_duration * sample_rate)
        
        if beat_end > total_samples:
            beat_end = total_samples
        
        # Drums track
        if drums_pattern[i % len(drums_pattern)] > 0.5:
            # Generate kick drum
            kick_freq = 60 + (energy * 20)  # 60-80 Hz
            kick_samples = int(0.1 * sample_rate)  # 100ms kick
            kick_audio = np.sin(2 * np.pi * kick_freq * np.linspace(0, 0.1, kick_samples))
            kick_audio *= np.exp(-np.linspace(0, 5, kick_samples))  # Decay envelope
            
            if beat_start + kick_samples < total_samples:
                drums_track[beat_start:beat_start + kick_samples] += kick_audio
        
        # Bass track (808s)
        if bass_pattern[i % len(bass_pattern)] > 0.5:
            # Generate 808 bass
            bass_freq = 40 + (key * 2)  # 40-64 Hz based on key
            bass_samples = int(0.5 * sample_rate)  # 500ms 808
            bass_audio = np.sin(2 * np.pi * bass_freq * np.linspace(0, 0.5, bass_samples))
            bass_audio *= np.exp(-np.linspace(0, 3, bass_samples))  # Decay envelope
            
            if beat_start + bass_samples < total_samples:
                bass_track[beat_start:beat_start + bass_samples] += bass_audio
        
        # Melody track
        if melody_pattern[i % len(melody_pattern)] > 0.5:
            # Generate melody
            melody_freq = 220 + (key * 20)  # 220-440 Hz based on key
            melody_samples = int(0.3 * sample_rate)  # 300ms melody
            melody_audio = np.sin(2 * np.pi * melody_freq * np.linspace(0, 0.3, melody_samples))
            melody_audio *= np.exp(-np.linspace(0, 2, melody_samples))  # Decay envelope
            
            if beat_start + melody_samples < total_samples:
                melody_track[beat_start:beat_start + melody_samples] += melody_audio
        
        # FX track
        if fx_pattern[i % len(fx_pattern)] > 0.5:
            # Generate FX
            fx_freq = 1000 + (complexity * 1000)  # 1000-2000 Hz
            fx_samples = int(0.1 * sample_rate)  # 100ms FX
            fx_audio = np.sin(2 * np.pi * fx_freq * np.linspace(0, 0.1, fx_samples))
            fx_audio *= np.exp(-np.linspace(0, 4, fx_samples))  # Decay envelope
            
            if beat_start + fx_samples < total_samples:
                fx_track[beat_start:beat_start + fx_samples] += fx_audio
    
    # Mix all tracks
    mixed_audio = drums_track + bass_track + melody_track + fx_track
    
    # Normalize audio
    if np.max(np.abs(mixed_audio)) > 0:
        mixed_audio = mixed_audio / np.max(np.abs(mixed_audio)) * 0.8
    
    return mixed_audio, sample_rate, {
        'drums_pattern': drums_pattern.tolist(),
        'bass_pattern': bass_pattern.tolist(),
        'melody_pattern': melody_pattern.tolist(),
        'fx_pattern': fx_pattern.tolist(),
        'tempo': tempo,
        'key': key,
        'energy': energy,
        'complexity': complexity
    }

def save_metro_beat(audio, sample_rate, metadata, filename):
    """Save the generated Metro Boomin beat"""
    print(f"💾 Saving Metro Boomin beat: {filename}")
    
    # Save audio file
    sf.write(filename, audio, sample_rate)
    
    # Save metadata
    metadata_file = filename.replace('.wav', '.json')
    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"✅ Saved: {filename}")
    print(f"✅ Metadata: {metadata_file}")

def main():
    print("🎵 Metro Boomin AI Beat Generator")
    print("=" * 60)
    print("📋 This generates beats using the trained Metro Boomin AI")
    print("🎯 Goal: Create authentic Metro Boomin-style beats")
    print("🧠 Uses learned arrangement patterns from AI training")
    print()
    
    # Load trained model
    model, producer_map = load_trained_model()
    
    # Generate Metro Boomin beat
    audio, sample_rate, metadata = generate_metro_beat(model, producer_map, duration=120)
    
    # Save beat
    output_dir = "public/ai_generated_samples"
    os.makedirs(output_dir, exist_ok=True)
    
    filename = os.path.join(output_dir, "metro_ai_stem_beat.wav")
    save_metro_beat(audio, sample_rate, metadata, filename)
    
    print("\n" + "=" * 60)
    print("✅ Metro Boomin AI beat generation completed!")
    print(f"📁 Beat saved as: {filename}")
    print("🎵 Ready to play in the app!")

if __name__ == "__main__":
    main()


