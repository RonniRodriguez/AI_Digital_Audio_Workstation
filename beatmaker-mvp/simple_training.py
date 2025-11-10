#!/usr/bin/env python3
"""
Simplified Producer-AI Training Pipeline
Implements the dual-training approach with stem generation and full-length instrumentals
"""

import os
import pandas as pd
import numpy as np
import librosa
import soundfile as sf
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import json
from tqdm import tqdm

class ProducerAITrainer:
    """Simplified trainer for Producer-AI system"""
    
    def __init__(self, metadata_path, audio_dir, output_dir="training_output"):
        self.metadata_path = metadata_path
        self.audio_dir = audio_dir
        self.output_dir = output_dir
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Load metadata
        self.metadata = pd.read_csv(metadata_path)
        print(f"📊 Loaded metadata: {len(self.metadata)} files")
        
        # Prepare encoders
        self.producer_encoder = LabelEncoder()
        self.stem_encoder = LabelEncoder()
        
        self.producer_encoder.fit(self.metadata['producer'].unique())
        self.stem_encoder.fit(self.metadata['stem_type'].unique())
        
        print(f"👥 Producers: {len(self.producer_encoder.classes_)}")
        print(f"🎵 Stem types: {len(self.stem_encoder.classes_)}")
        
        # Create producer and stem mappings
        self.producer_to_idx = {producer: idx for idx, producer in enumerate(self.producer_encoder.classes_)}
        self.stem_to_idx = {stem: idx for idx, stem in enumerate(self.stem_encoder.classes_)}
        
        # Split data
        self.train_data, self.val_data = train_test_split(
            self.metadata, test_size=0.2, random_state=42
        )
        
        print(f"📊 Training samples: {len(self.train_data)}")
        print(f"📊 Validation samples: {len(self.val_data)}")
    
    def extract_audio_features(self, audio_path):
        """Extract features from audio file"""
        try:
            audio, sr = librosa.load(audio_path, sr=16000)
            
            # Extract features
            features = {
                'duration': len(audio) / sr,
                'rms': np.mean(librosa.feature.rms(y=audio)),
                'spectral_centroid': np.mean(librosa.feature.spectral_centroid(y=audio, sr=sr)),
                'spectral_rolloff': np.mean(librosa.feature.spectral_rolloff(y=audio, sr=sr)),
                'zero_crossing_rate': np.mean(librosa.feature.zero_crossing_rate(audio)),
                'mfcc': np.mean(librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13), axis=1),
                'chroma': np.mean(librosa.feature.chroma(y=audio, sr=sr), axis=1),
                'tempo': librosa.beat.tempo(y=audio, sr=sr)[0]
            }
            
            return features, audio
            
        except Exception as e:
            print(f"❌ Error processing {audio_path}: {e}")
            return None, None
    
    def prepare_training_data(self):
        """Prepare training data with features"""
        print("🎵 Preparing training data...")
        
        training_data = []
        
        for idx, row in tqdm(self.train_data.iterrows(), total=len(self.train_data), desc="Extracting features"):
            audio_path = os.path.join(self.audio_dir, row['file_path'])
            
            if not os.path.exists(audio_path):
                continue
            
            features, audio = self.extract_audio_features(audio_path)
            
            if features is not None:
                training_data.append({
                    'file_path': row['file_path'],
                    'producer': row['producer'],
                    'stem_type': row['stem_type'],
                    'features': features,
                    'audio_length': len(audio) if audio is not None else 0
                })
        
        self.training_data = training_data
        print(f"✅ Prepared {len(training_data)} training samples")
        
        return training_data
    
    def create_producer_style_profiles(self):
        """Create style profiles for each producer"""
        print("🎨 Creating producer style profiles...")
        
        style_profiles = {}
        
        for producer in self.producer_encoder.classes_:
            producer_data = self.metadata[self.metadata['producer'] == producer]
            
            # Calculate average features
            avg_bpm = producer_data['bpm'].mean()
            avg_duration = producer_data['duration'].mean()
            
            # Get stem type distribution
            stem_distribution = producer_data['stem_type'].value_counts().to_dict()
            
            # Get key distribution
            key_distribution = producer_data['key'].value_counts().to_dict()
            
            style_profiles[producer] = {
                'avg_bpm': avg_bpm,
                'avg_duration': avg_duration,
                'stem_distribution': stem_distribution,
                'key_distribution': key_distribution,
                'total_files': len(producer_data)
            }
        
        # Save style profiles
        with open(os.path.join(self.output_dir, 'producer_style_profiles.json'), 'w') as f:
            json.dump(style_profiles, f, indent=2)
        
        print("✅ Producer style profiles created")
        return style_profiles
    
    def create_arrangement_templates(self):
        """Create arrangement templates for each producer"""
        print("🎼 Creating arrangement templates...")
        
        templates = {
            'metro': {
                'structure': ['intro', 'verse', 'hook', 'verse2', 'hook', 'bridge', 'hook', 'outro'],
                'typical_length': 180,
                'intro_length': 16,
                'verse_length': 32,
                'hook_length': 16,
                'bridge_length': 16,
                'outro_length': 8,
                'style_notes': 'Dark trap, heavy 808s, cinematic atmosphere'
            },
            'pierre': {
                'structure': ['intro', 'loop', 'drop', 'loop', 'outro'],
                'typical_length': 120,
                'intro_length': 8,
                'loop_length': 32,
                'drop_length': 16,
                'outro_length': 8,
                'style_notes': 'Dreamy synths, ethereal, atmospheric'
            },
            'kanye': {
                'structure': ['intro', 'verse', 'hook', 'verse2', 'hook', 'bridge', 'hook', 'outro'],
                'typical_length': 240,
                'intro_length': 24,
                'verse_length': 40,
                'hook_length': 20,
                'bridge_length': 20,
                'outro_length': 16,
                'style_notes': 'Soulful, sample-based, experimental'
            },
            'tm88': {
                'structure': ['intro', 'verse', 'hook', 'verse2', 'hook', 'outro'],
                'typical_length': 150,
                'intro_length': 12,
                'verse_length': 24,
                'hook_length': 16,
                'outro_length': 8,
                'style_notes': 'Aggressive trap, hard-hitting'
            },
            'wheezy': {
                'structure': ['intro', 'verse', 'hook', 'verse2', 'hook', 'outro'],
                'typical_length': 160,
                'intro_length': 16,
                'verse_length': 32,
                'hook_length': 16,
                'outro_length': 8,
                'style_notes': 'Spacey, bouncy, atmospheric'
            }
        }
        
        # Save templates
        with open(os.path.join(self.output_dir, 'arrangement_templates.json'), 'w') as f:
            json.dump(templates, f, indent=2)
        
        print("✅ Arrangement templates created")
        return templates
    
    def generate_stem_samples(self, num_samples=10):
        """Generate sample stems using simple rules"""
        print("🎵 Generating stem samples...")
        
        samples_dir = os.path.join(self.output_dir, "generated_stems")
        os.makedirs(samples_dir, exist_ok=True)
        
        producers = list(self.producer_encoder.classes_)
        stem_types = list(self.stem_encoder.classes_)
        
        for i in range(num_samples):
            producer = np.random.choice(producers)
            stem_type = np.random.choice(stem_types)
            
            # Generate simple audio based on stem type
            duration = 2.0  # 2 seconds
            sr = 16000
            t = np.linspace(0, duration, int(sr * duration))
            
            if stem_type == 'drums':
                # Generate drum pattern
                audio = np.zeros_like(t)
                # Kick on 1 and 3
                kick_times = [0, 0.5, 1.0, 1.5]
                for kick_time in kick_times:
                    if kick_time < duration:
                        start_idx = int(kick_time * sr)
                        end_idx = min(start_idx + int(0.1 * sr), len(audio))
                        audio[start_idx:end_idx] += np.sin(2 * np.pi * 60 * t[start_idx:end_idx]) * 0.5
                
                # Hi-hat on 8th notes
                for beat in np.arange(0, duration, 0.25):
                    if beat < duration:
                        start_idx = int(beat * sr)
                        end_idx = min(start_idx + int(0.05 * sr), len(audio))
                        audio[start_idx:end_idx] += np.sin(2 * np.pi * 8000 * t[start_idx:end_idx]) * 0.1
                        
            elif stem_type == 'bass':
                # Generate bass line
                audio = np.sin(2 * np.pi * 60 * t) * 0.3  # Low frequency
                
            elif stem_type == 'synths':
                # Generate synth melody
                audio = np.sin(2 * np.pi * 440 * t) * 0.2  # A4 note
                
            elif stem_type == 'fx':
                # Generate atmospheric effect
                audio = np.random.normal(0, 0.1, len(t))  # White noise
                
            else:  # midi
                # Generate simple tone
                audio = np.sin(2 * np.pi * 220 * t) * 0.2  # A3 note
            
            # Apply producer-specific characteristics
            if producer == 'metro':
                # Dark, heavy
                audio *= 1.2
                audio = np.clip(audio, -1, 1)
            elif producer == 'pierre':
                # Dreamy, ethereal
                audio = np.convolve(audio, np.ones(10)/10, mode='same')  # Smooth
            elif producer == 'kanye':
                # Soulful, warm
                audio *= 0.8
                audio += np.sin(2 * np.pi * 110 * t) * 0.1  # Add harmonics
            
            # Save audio
            filename = f"generated_{producer}_{stem_type}_{i:03d}.wav"
            filepath = os.path.join(samples_dir, filename)
            sf.write(filepath, audio, sr)
            
            print(f"✅ Generated: {filename}")
    
    def generate_full_instrumental_samples(self, num_samples=5):
        """Generate full instrumental samples"""
        print("🎼 Generating full instrumental samples...")
        
        instrumentals_dir = os.path.join(self.output_dir, "generated_instrumentals")
        os.makedirs(instrumentals_dir, exist_ok=True)
        
        producers = list(self.producer_encoder.classes_)
        
        for i in range(num_samples):
            producer = np.random.choice(producers)
            
            # Generate multi-track instrumental
            duration = 10.0  # 10 seconds
            sr = 16000
            t = np.linspace(0, duration, int(sr * duration))
            
            # Generate each track
            tracks = {}
            
            # Drums
            drums = np.zeros_like(t)
            for beat in np.arange(0, duration, 0.5):
                if beat < duration:
                    start_idx = int(beat * sr)
                    end_idx = min(start_idx + int(0.1 * sr), len(drums))
                    drums[start_idx:end_idx] += np.sin(2 * np.pi * 60 * t[start_idx:end_idx]) * 0.3
            tracks['drums'] = drums
            
            # Bass
            bass = np.sin(2 * np.pi * 60 * t) * 0.2
            tracks['bass'] = bass
            
            # Synths
            synths = np.sin(2 * np.pi * 440 * t) * 0.15
            tracks['synths'] = synths
            
            # FX
            fx = np.random.normal(0, 0.05, len(t))
            tracks['fx'] = fx
            
            # Save each track
            for track_name, track_audio in tracks.items():
                filename = f"full_{producer}_{track_name}_{i:03d}.wav"
                filepath = os.path.join(instrumentals_dir, filename)
                sf.write(filepath, track_audio, sr)
            
            # Mix all tracks together
            mixed = sum(tracks.values()) / len(tracks)
            mixed = np.clip(mixed, -1, 1)
            
            filename = f"full_{producer}_mixed_{i:03d}.wav"
            filepath = os.path.join(instrumentals_dir, filename)
            sf.write(filepath, mixed, sr)
            
            print(f"✅ Generated full instrumental: {producer} #{i+1}")
    
    def create_training_summary(self):
        """Create a summary of the training setup"""
        print("📊 Creating training summary...")
        
        summary = {
            'dataset_info': {
                'total_files': len(self.metadata),
                'producers': list(self.producer_encoder.classes_),
                'stem_types': list(self.stem_encoder.classes_),
                'training_samples': len(self.train_data),
                'validation_samples': len(self.val_data)
            },
            'producer_distribution': self.metadata['producer'].value_counts().to_dict(),
            'stem_type_distribution': self.metadata['stem_type'].value_counts().to_dict(),
            'bpm_distribution': {
                'min': self.metadata['bpm'].min(),
                'max': self.metadata['bpm'].max(),
                'mean': self.metadata['bpm'].mean()
            },
            'key_distribution': self.metadata['key'].value_counts().to_dict()
        }
        
        # Save summary
        with open(os.path.join(self.output_dir, 'training_summary.json'), 'w') as f:
            json.dump(summary, f, indent=2)
        
        print("✅ Training summary created")
        return summary

def main():
    """Main training pipeline"""
    print("🎵 Producer-AI Simplified Training Pipeline")
    print("=" * 50)
    
    # Initialize trainer
    trainer = ProducerAITrainer(
        metadata_path="dataset_12GB/metadata.csv",
        audio_dir="dataset_12GB",
        output_dir="training_output"
    )
    
    # Phase 1: Prepare training data
    print("\n🎵 Phase 1: Preparing Training Data")
    training_data = trainer.prepare_training_data()
    
    # Phase 2: Create style profiles
    print("\n🎨 Phase 2: Creating Producer Style Profiles")
    style_profiles = trainer.create_producer_style_profiles()
    
    # Phase 3: Create arrangement templates
    print("\n🎼 Phase 3: Creating Arrangement Templates")
    templates = trainer.create_arrangement_templates()
    
    # Phase 4: Generate stem samples
    print("\n🎵 Phase 4: Generating Stem Samples")
    trainer.generate_stem_samples(num_samples=20)
    
    # Phase 5: Generate full instrumental samples
    print("\n🎼 Phase 5: Generating Full Instrumental Samples")
    trainer.generate_full_instrumental_samples(num_samples=10)
    
    # Phase 6: Create training summary
    print("\n📊 Phase 6: Creating Training Summary")
    summary = trainer.create_training_summary()
    
    print("\n✅ Training pipeline complete!")
    print(f"📁 Output directory: {trainer.output_dir}")
    print(f"🎵 Generated stems: {trainer.output_dir}/generated_stems/")
    print(f"🎼 Generated instrumentals: {trainer.output_dir}/generated_instrumentals/")
    print(f"📊 Training summary: {trainer.output_dir}/training_summary.json")

if __name__ == "__main__":
    main()


