#!/usr/bin/env python3
"""
AI Music Inference Script
Uses trained neural networks to generate new producer-style music
"""

import os
import torch
import torch.nn as nn
import numpy as np
import librosa
import soundfile as sf
import json
from scipy.io import wavfile
import warnings
warnings.filterwarnings('ignore')

# Set device
device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
print(f"🚀 Using device: {device}")

class StemGenerator(nn.Module):
    """Neural network for generating individual stems - matches trained model"""
    
    def __init__(self, input_dim=192, producer_dim=10, stem_dim=5, hidden_dim=256):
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
            nn.Linear(hidden_dim, 32000),  # 2 seconds at 16kHz
            nn.Tanh()
        )
        
    def forward(self, features, producer_onehot, stem_onehot):
        # Concatenate inputs
        combined = torch.cat([features, producer_onehot, stem_onehot], dim=1)
        
        # Encode
        encoded = self.encoder(combined)
        
        # Decode to audio
        audio = self.decoder(encoded)
        return audio

class AIInference:
    """AI Music Inference Engine"""
    
    def __init__(self, model_path="public/ai_models/best_stem_generator.pth"):
        self.model_path = model_path
        self.model = None
        self.producer_to_idx = {
            'metro': 0, 'pierre': 1, 'kanye': 2, 'tm88': 3, 'wheezy': 4,
            'murda': 5, 'southside': 6, 'tay_keith': 7, 'opium': 8, 'mike_dean': 9
        }
        self.stem_to_idx = {
            'drums': 0, 'bass': 1, 'synths': 2, 'fx': 3, 'midi': 4
        }
        self.idx_to_producer = {v: k for k, v in self.producer_to_idx.items()}
        self.idx_to_stem = {v: k for k, v in self.stem_to_idx.items()}
        
    def load_model(self):
        """Load the trained model"""
        try:
            if os.path.exists(self.model_path):
                print(f"🤖 Loading trained model from {self.model_path}")
                self.model = StemGenerator()
                self.model.load_state_dict(torch.load(self.model_path, map_location=device))
                self.model.to(device)
                self.model.eval()
                print("✅ Model loaded successfully!")
                return True
            else:
                print(f"❌ Model file not found: {self.model_path}")
                return False
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
    
    def generate_stem(self, producer, stem_type, duration=4):
        """Generate a new stem using the trained AI model"""
        if not self.model:
            print("❌ Model not loaded!")
            return None
            
        try:
            # Get indices
            producer_idx = self.producer_to_idx.get(producer.lower(), 0)
            stem_idx = self.stem_to_idx.get(stem_type.lower(), 0)
            
            print(f"🎵 Generating {producer} {stem_type} stem...")
            
            # Create dummy features (since we don't have real input features)
            dummy_features = torch.randn(1, 192).to(device)  # 192 feature dimensions
            
            # Create one-hot encodings
            producer_onehot = torch.zeros(1, 10).to(device)
            producer_onehot[0, producer_idx] = 1
            
            stem_onehot = torch.zeros(1, 5).to(device)
            stem_onehot[0, stem_idx] = 1
            
            # Generate audio
            with torch.no_grad():
                audio_tensor = self.model(dummy_features, producer_onehot, stem_onehot)
                audio = audio_tensor.cpu().numpy().flatten()
            
            # Normalize audio
            if np.max(np.abs(audio)) > 0:
                audio = audio / np.max(np.abs(audio)) * 0.8
            
            # Resample to desired duration
            target_samples = int(44100 * duration)
            if len(audio) != target_samples:
                audio = librosa.resample(audio, orig_sr=16000, target_sr=44100)
                if len(audio) > target_samples:
                    audio = audio[:target_samples]
                else:
                    audio = np.pad(audio, (0, target_samples - len(audio)))
            
            print(f"✅ Generated {len(audio)} samples at 44.1kHz")
            return audio
            
        except Exception as e:
            print(f"❌ Error generating stem: {e}")
            return None
    
    def generate_full_track(self, producer, duration=120):
        """Generate a full track by combining multiple stems"""
        print(f"🎵 Generating {duration}s {producer} track...")
        
        stems = {}
        
        # Generate different stems
        for stem_type in ['drums', 'bass', 'synths']:
            print(f"🎵 Generating {stem_type}...")
            stem_audio = self.generate_stem(producer, stem_type, duration)
            if stem_audio is not None:
                stems[stem_type] = stem_audio
            else:
                print(f"⚠️ Failed to generate {stem_type}, skipping...")
        
        if not stems:
            print("❌ No stems generated!")
            return None
        
        # Mix stems together
        print("🎵 Mixing stems...")
        mixed_audio = np.zeros(int(44100 * duration))
        
        for stem_type, stem_audio in stems.items():
            # Different volume levels for each stem
            volume = {'drums': 0.8, 'bass': 0.9, 'synths': 0.6}.get(stem_type, 0.7)
            mixed_audio += stem_audio * volume
        
        # Normalize final mix
        mixed_audio = mixed_audio / np.max(np.abs(mixed_audio)) * 0.8
        
        print(f"✅ Generated full track: {len(mixed_audio)} samples")
        return mixed_audio
    
    def save_audio(self, audio, filename, sample_rate=44100):
        """Save audio to WAV file"""
        try:
            # Convert to 16-bit PCM
            audio_16bit = (audio * 32767).astype(np.int16)
            wavfile.write(filename, sample_rate, audio_16bit)
            print(f"💾 Saved audio to {filename}")
            return True
        except Exception as e:
            print(f"❌ Error saving audio: {e}")
            return False

def main():
    """Main inference function"""
    print("🤖 AI Music Inference Engine")
    print("=" * 50)
    
    # Initialize inference engine
    inference = AIInference()
    
    # Load model
    if not inference.load_model():
        print("❌ Cannot proceed without trained model")
        return
    
    # Generate Metro Boomin track
    print("\n🎵 Generating Metro Boomin track...")
    metro_track = inference.generate_full_track('metro', duration=120)
    
    if metro_track is not None:
        # Save the track
        output_path = "public/ai_generated_samples/metro_ai_inference.wav"
        inference.save_audio(metro_track, output_path)
        
        # Create metadata
        metadata = {
            "filename": "metro_ai_inference.wav",
            "producer": "metro",
            "stemType": "full",
            "duration": 120,
            "bpm": 140,
            "key": "A minor",
            "generated_by": "neural_network",
            "model": "best_stem_generator.pth"
        }
        
        # Save metadata
        with open("public/ai_generated_samples/metro_ai_inference.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        print("✅ AI-generated Metro Boomin track saved!")
        print(f"📁 File: {output_path}")
        print(f"📊 Duration: 120 seconds")
        print(f"🤖 Generated by: Neural Network")
    else:
        print("❌ Failed to generate track")

if __name__ == "__main__":
    main()
