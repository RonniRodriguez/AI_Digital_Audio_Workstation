#!/usr/bin/env python3
"""
Fix song generation to create proper 2-3 minute tracks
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

class FixedSongGenerator:
    """Fixed song generator that creates proper 2-3 minute tracks"""
    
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
        stage1_checkpoint = torch.load('stage1_vae_final.pth', map_location=self.device)
        self.stage1_model = SampleVAE(
            input_dim=stage1_checkpoint['input_dim'],
            latent_dim=stage1_checkpoint['latent_dim'],
            hidden_dims=stage1_checkpoint['hidden_dims']
        ).to(self.device)
        self.stage1_model.load_state_dict(stage1_checkpoint['model_state_dict'])
        self.stage1_model.eval()
        
        # Stage 2: Pattern Transformer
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
        
        # Stage 4: Refinement Model
        stage4_checkpoint = torch.load('stage4_refinement_final.pth', map_location=self.device)
        self.stage4_model = AudioRefinementModel(
            input_dim=stage4_checkpoint['input_dim'],
            hidden_dim=stage4_checkpoint['hidden_dim']
        ).to(self.device)
        self.stage4_model.load_state_dict(stage4_checkpoint['model_state_dict'])
        self.stage4_model.eval()
        
        print("✅ Models loaded successfully!")
    
    def generate_drum_loop(self, producer_id, duration=4.0):
        """Generate a drum loop using Stage 2"""
        with torch.no_grad():
            # Generate multiple loops and concatenate
            loops = []
            num_loops = int(duration / 4.0)  # 4-second loops
            
            for _ in range(num_loops):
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
                
                loops.append(output_audio)
            
            # Concatenate loops
            full_loop = np.concatenate(loops)
            
            # Normalize
            if np.max(np.abs(full_loop)) > 0:
                full_loop = full_loop / np.max(np.abs(full_loop))
            
            return full_loop
    
    def generate_bass_line(self, producer_id, duration=4.0):
        """Generate a bass line using Stage 1"""
        with torch.no_grad():
            # Generate bass samples
            z = torch.randn(1, self.stage1_model.latent_dim).to(self.device)
            generated_sample = self.stage1_model.decode(z)
            bass_sample = generated_sample[0].cpu().numpy()
            
            # Normalize
            if np.max(np.abs(bass_sample)) > 0:
                bass_sample = bass_sample / np.max(np.abs(bass_sample))
            
            # Create bass line by repeating and varying the sample
            sample_rate = 22050
            target_length = int(sample_rate * duration)
            
            # Create a simple bass pattern
            bass_line = np.zeros(target_length)
            beat_length = sample_rate // 2  # Half second beats
            
            for i in range(0, target_length, beat_length):
                if i + len(bass_sample) <= target_length:
                    # Vary the sample slightly
                    variation = bass_sample * np.random.uniform(0.7, 1.3)
                    bass_line[i:i + len(variation)] += variation * 0.3
            
            return bass_line
    
    def generate_melody(self, producer_id, duration=4.0):
        """Generate a melody using Stage 1"""
        with torch.no_grad():
            # Generate melody samples
            z = torch.randn(1, self.stage1_model.latent_dim).to(self.device)
            generated_sample = self.stage1_model.decode(z)
            melody_sample = generated_sample[0].cpu().numpy()
            
            # Normalize
            if np.max(np.abs(melody_sample)) > 0:
                melody_sample = melody_sample / np.max(np.abs(melody_sample))
            
            # Create melody by repeating and varying the sample
            sample_rate = 22050
            target_length = int(sample_rate * duration)
            
            melody_line = np.zeros(target_length)
            note_length = sample_rate // 4  # Quarter second notes
            
            for i in range(0, target_length, note_length):
                if i + len(melody_sample) <= target_length:
                    # Vary the sample and add some pitch variation
                    variation = melody_sample * np.random.uniform(0.5, 1.5)
                    melody_line[i:i + len(variation)] += variation * 0.2
            
            return melody_line
    
    def generate_full_song(self, producer, duration=120.0):
        """Generate a full 2-minute song"""
        producer_id = self.producer_map[producer]
        sample_rate = 22050
        total_samples = int(sample_rate * duration)
        
        print(f"🎵 Generating {duration}s song for {producer.upper()}...")
        
        # Initialize track
        full_song = np.zeros(total_samples)
        
        # Generate different sections
        section_duration = duration / 4  # 4 sections
        
        for section in range(4):
            start_time = section * section_duration
            start_sample = int(start_time * sample_rate)
            end_sample = int((start_time + section_duration) * sample_rate)
            section_length = end_sample - start_sample
            
            print(f"   🎵 Generating section {section + 1}/4...")
            
            # Generate drums
            drums = self.generate_drum_loop(producer_id, section_duration)
            if len(drums) > section_length:
                drums = drums[:section_length]
            elif len(drums) < section_length:
                drums = np.pad(drums, (0, section_length - len(drums)), mode='constant')
            
            # Generate bass
            bass = self.generate_bass_line(producer_id, section_duration)
            if len(bass) > section_length:
                bass = bass[:section_length]
            elif len(bass) < section_length:
                bass = np.pad(bass, (0, section_length - len(bass)), mode='constant')
            
            # Generate melody
            melody = self.generate_melody(producer_id, section_duration)
            if len(melody) > section_length:
                melody = melody[:section_length]
            elif len(melody) < section_length:
                melody = np.pad(melody, (0, section_length - len(melody)), mode='constant')
            
            # Mix the tracks
            section_audio = drums * 0.4 + bass * 0.3 + melody * 0.3
            
            # Add to full song
            full_song[start_sample:end_sample] = section_audio
        
        # Apply producer-specific effects
        full_song = apply_audio_effects(full_song, producer_id)
        
        # Normalize
        if np.max(np.abs(full_song)) > 0:
            full_song = full_song / np.max(np.abs(full_song))
        
        return full_song
    
    def refine_song(self, song, producer):
        """Refine the song using Stage 4"""
        producer_id = self.producer_map[producer]
        
        # Split into 1-second segments and refine each
        segment_length = 22050  # 1 second
        refined_segments = []
        
        for i in range(0, len(song), segment_length):
            segment = song[i:i + segment_length]
            if len(segment) == segment_length:
                with torch.no_grad():
                    # Convert to tensor
                    audio_tensor = torch.FloatTensor(segment).unsqueeze(0).to(self.device)
                    producer_tensor = torch.tensor([producer_id]).to(self.device)
                    
                    # Apply neural refinement
                    refined_tensor = self.stage4_model(audio_tensor, producer_tensor)
                    refined_segment = refined_tensor[0].cpu().numpy()
                    
                    # Apply producer-specific effects
                    refined_segment = apply_audio_effects(refined_segment, producer_id)
                    
                    refined_segments.append(refined_segment)
            else:
                # Pad last segment
                padded_segment = np.pad(segment, (0, segment_length - len(segment)), mode='constant')
                refined_segments.append(padded_segment)
        
        return np.concatenate(refined_segments)

def generate_fixed_songs():
    """Generate proper 2-minute songs for all producers"""
    print("🎵 Generating Fixed Songs")
    print("=" * 60)
    
    # Initialize generator
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    generator = FixedSongGenerator(device=device)
    
    # Generate songs for all producers
    producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
    
    os.makedirs('fixed_songs', exist_ok=True)
    
    for producer in producers:
        print(f"\n🎵 Generating song for {producer.upper()}")
        
        # Generate full song
        song = generator.generate_full_song(producer, duration=120.0)  # 2 minutes
        
        # Refine the song
        print("   🎵 Refining song...")
        refined_song = generator.refine_song(song, producer)
        
        # Save the song
        filename = f'fixed_songs/{producer}_song_2min.wav'
        sf.write(filename, refined_song, 22050)
        print(f"   ✅ Generated: {filename}")
        
        # Also create a 30-second version
        short_song = refined_song[:int(22050 * 30)]  # 30 seconds
        short_filename = f'fixed_songs/{producer}_song_30s.wav'
        sf.write(short_filename, short_song, 22050)
        print(f"   ✅ Generated: {short_filename}")
    
    print("\n✅ Fixed song generation completed!")

if __name__ == "__main__":
    generate_fixed_songs()


