#!/usr/bin/env python3
"""
Complete AI Music Generation Pipeline
Integrates all 4 stages for end-to-end music generation
"""

import os
import torch
import torch.nn as nn
import numpy as np
import librosa
import soundfile as sf
from pathlib import Path
import json
from tqdm import tqdm

# Import all stage models
from stage1_sample_vae import SampleVAE
from stage2_pattern_transformer import PatternTransformer
from stage3_arrangement_model import ArrangementModel, SectionEncoder
from stage4_refinement import AudioRefinementModel, apply_audio_effects

class CompleteAIPipeline:
    """Complete AI music generation pipeline integrating all 4 stages"""
    
    def __init__(self, device='cpu'):
        self.device = device
        
        # Producer mapping
        self.producer_map = {
            'mike_dean': 0,
            'pierre': 1,
            'metro': 2,
            'f1lthy': 3,
            'don_cannon': 4
        }
        
        # Load all trained models
        self.load_models()
    
    def load_models(self):
        """Load all trained models"""
        print("🔄 Loading AI models...")
        
        # Stage 1: Sample VAE
        print("   📁 Loading Stage 1 VAE...")
        stage1_checkpoint = torch.load('stage1_vae_final.pth', map_location=self.device)
        self.stage1_model = SampleVAE(
            input_dim=stage1_checkpoint['input_dim'],
            latent_dim=stage1_checkpoint['latent_dim'],
            hidden_dims=stage1_checkpoint['hidden_dims']
        ).to(self.device)
        self.stage1_model.load_state_dict(stage1_checkpoint['model_state_dict'])
        self.stage1_model.eval()
        
        # Stage 2: Pattern Transformer
        print("   📁 Loading Stage 2 Transformer...")
        stage2_checkpoint = torch.load('stage2_transformer_final.pth', map_location=self.device)
        self.stage2_model = PatternTransformer(
            input_dim=stage2_checkpoint['input_dim'],
            d_model=stage2_checkpoint['d_model'],
            nhead=stage2_checkpoint['nhead'],
            num_layers=stage2_checkpoint['num_layers'],
            max_len=stage2_checkpoint['max_len']
        ).to(self.device)
        self.stage2_model.load_state_dict(stage2_checkpoint['model_state_dict'])
        self.stage2_model.eval()
        
        # Stage 3: Arrangement Model
        print("   📁 Loading Stage 3 Arrangement...")
        stage3_checkpoint = torch.load('stage3_arrangement_final.pth', map_location=self.device)
        self.stage3_model = ArrangementModel(
            section_dim=stage3_checkpoint['section_dim'],
            hidden_dim=stage3_checkpoint['hidden_dim'],
            num_sections=stage3_checkpoint['num_sections']
        ).to(self.device)
        self.stage3_model.load_state_dict(stage3_checkpoint['model_state_dict'])
        self.stage3_model.eval()
        
        # Stage 4: Refinement Model
        print("   📁 Loading Stage 4 Refinement...")
        stage4_checkpoint = torch.load('stage4_refinement_final.pth', map_location=self.device)
        self.stage4_model = AudioRefinementModel(
            input_dim=stage4_checkpoint['input_dim'],
            hidden_dim=stage4_checkpoint['hidden_dim']
        ).to(self.device)
        self.stage4_model.load_state_dict(stage4_checkpoint['model_state_dict'])
        self.stage4_model.eval()
        
        print("✅ All models loaded successfully!")
    
    def generate_samples(self, producer, sample_type, num_samples=5):
        """Stage 1: Generate individual samples"""
        producer_id = self.producer_map[producer]
        
        with torch.no_grad():
            # Generate random latent vectors
            z = torch.randn(num_samples, self.stage1_model.latent_dim).to(self.device)
            
            # Decode to audio
            generated_samples = self.stage1_model.decode(z)
            
            samples = []
            for i, sample in enumerate(generated_samples):
                audio = sample.cpu().numpy()
                
                # Normalize
                if np.max(np.abs(audio)) > 0:
                    audio = audio / np.max(np.abs(audio))
                
                samples.append(audio)
            
            return samples
    
    def generate_loop(self, producer, duration=4.0):
        """Stage 2: Generate musical loop"""
        producer_id = self.producer_map[producer]
        
        with torch.no_grad():
            # Generate random sequence
            seq_len = 3
            window_size = 22050
            
            sequence = torch.randn(1, seq_len, window_size).to(self.device)
            producer_tensor = torch.tensor([producer_id]).to(self.device)
            
            # Generate loop
            generated = self.stage2_model(sequence, producer_tensor)
            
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
    
    def generate_song(self, producer, duration=30.0):
        """Stage 3: Generate full song"""
        producer_id = self.producer_map[producer]
        
        with torch.no_grad():
            # Create random sections
            section_encoder = SectionEncoder().to(self.device)
            sections = []
            
            for i in range(4):
                # Generate random section
                random_section = torch.randn(22050).to(self.device)
                encoded_section = section_encoder(random_section)
                sections.append(encoded_section)
            
            sections = torch.stack(sections).unsqueeze(0)  # (1, 4, section_dim)
            
            # Define section types
            section_types = torch.tensor([[0, 1, 2, 3]]).to(self.device)  # intro, verse, chorus, outro
            producer_tensor = torch.tensor([producer_id]).to(self.device)
            
            # Generate song
            generated_audio, _ = self.stage3_model(sections, producer_tensor, section_types)
            
            # Convert to numpy
            song_audio = generated_audio[0].cpu().numpy()
            
            # Normalize
            if np.max(np.abs(song_audio)) > 0:
                song_audio = song_audio / np.max(np.abs(song_audio))
            
            return song_audio
    
    def refine_audio(self, audio, producer):
        """Stage 4: Refine and master audio"""
        producer_id = self.producer_map[producer]
        
        with torch.no_grad():
            # Ensure audio is 1 second
            if len(audio) > 22050:
                audio = audio[:22050]
            elif len(audio) < 22050:
                audio = np.pad(audio, (0, 22050 - len(audio)), mode='constant')
            
            # Convert to tensor
            audio_tensor = torch.FloatTensor(audio).unsqueeze(0).to(self.device)
            producer_tensor = torch.tensor([producer_id]).to(self.device)
            
            # Apply neural refinement
            refined_tensor = self.stage4_model(audio_tensor, producer_tensor)
            refined_audio = refined_tensor[0].cpu().numpy()
            
            # Apply producer-specific effects
            refined_audio = apply_audio_effects(refined_audio, producer_id)
            
            # Normalize
            if np.max(np.abs(refined_audio)) > 0:
                refined_audio = refined_audio / np.max(np.abs(refined_audio))
            
            return refined_audio
    
    def generate_complete_track(self, producer, track_type='song', duration=30.0):
        """Generate a complete track using all 4 stages"""
        print(f"🎵 Generating {track_type} for {producer.upper()}...")
        
        if track_type == 'sample':
            # Generate individual samples
            samples = self.generate_samples(producer, 'drums', num_samples=3)
            
            # Refine each sample
            refined_samples = []
            for sample in samples:
                refined = self.refine_audio(sample, producer)
                refined_samples.append(refined)
            
            return refined_samples
        
        elif track_type == 'loop':
            # Generate loop
            loop = self.generate_loop(producer, duration)
            
            # Refine loop
            refined_loop = self.refine_audio(loop, producer)
            
            return refined_loop
        
        elif track_type == 'song':
            # Generate full song
            song = self.generate_song(producer, duration)
            
            # Split into segments and refine each
            segment_length = 22050  # 1 second
            refined_segments = []
            
            for i in range(0, len(song), segment_length):
                segment = song[i:i + segment_length]
                if len(segment) == segment_length:
                    refined_segment = self.refine_audio(segment, producer)
                    refined_segments.append(refined_segment)
            
            if refined_segments:
                refined_song = np.concatenate(refined_segments)
                return refined_song
            else:
                return song
        
        else:
            raise ValueError(f"Unknown track type: {track_type}")

def test_complete_pipeline():
    """Test the complete AI pipeline"""
    print("🎵 Complete AI Music Generation Pipeline")
    print("=" * 80)
    
    # Initialize pipeline
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    pipeline = CompleteAIPipeline(device=device)
    
    # Test with all producers
    producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
    
    # Create output directory
    os.makedirs('ai_generated_tracks', exist_ok=True)
    
    print("\n🎵 Generating complete tracks...")
    
    for producer in producers:
        print(f"\n🎵 Generating tracks for {producer.upper()}")
        
        # Generate samples
        print("   🎵 Generating samples...")
        samples = pipeline.generate_complete_track(producer, 'sample')
        for i, sample in enumerate(samples):
            filename = f'ai_generated_tracks/{producer}_sample_{i:03d}.wav'
            sf.write(filename, sample, 22050)
            print(f"      ✅ Generated: {filename}")
        
        # Generate loop
        print("   🎵 Generating loop...")
        loop = pipeline.generate_complete_track(producer, 'loop', duration=4.0)
        filename = f'ai_generated_tracks/{producer}_loop.wav'
        sf.write(filename, loop, 22050)
        print(f"      ✅ Generated: {filename}")
        
        # Generate song
        print("   🎵 Generating song...")
        song = pipeline.generate_complete_track(producer, 'song', duration=30.0)
        filename = f'ai_generated_tracks/{producer}_song.wav'
        sf.write(filename, song, 22050)
        print(f"      ✅ Generated: {filename}")
    
    print("\n" + "=" * 80)
    print("✅ Complete AI Pipeline Test Completed!")
    print("🎵 Generated tracks for all 5 producers")
    print("📁 Check 'ai_generated_tracks' directory for results")

def main():
    print("🎵 Complete AI Music Generation Pipeline")
    print("=" * 80)
    print("🎯 Goal: End-to-end music generation using all 4 stages")
    print("🧠 Models: VAE + Transformer + LSTM + Refinement")
    print("📊 Input: Producer selection")
    print("📊 Output: Complete instrumental tracks")
    print()
    
    # Test the complete pipeline
    test_complete_pipeline()

if __name__ == "__main__":
    main()


