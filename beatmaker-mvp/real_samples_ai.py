#!/usr/bin/env python3
"""
Real Samples AI
Uses ACTUAL Metro samples from dataset with AI arrangement (no corruption)
"""

import os
import pandas as pd
import numpy as np
import librosa
import soundfile as sf
import json
import random
from pydub import AudioSegment
from pydub.playback import play
import warnings
warnings.filterwarnings('ignore')

class RealMetroSamplesAI:
    """AI that uses REAL Metro samples without corruption"""
    
    def __init__(self):
        self.metro_samples = {
            'kicks': [],
            'snares': [],
            'hihats': [],
            '808s': [],
            'synths': [],
            'fx': []
        }
        self.sample_rate = 44100
    
    def load_real_metro_samples(self):
        """Load ACTUAL Metro samples from the dataset"""
        print("📂 Loading REAL Metro samples from dataset...")
        
        metadata_path = "dataset_12GB/metadata.csv"
        if not os.path.exists(metadata_path):
            print("❌ No metadata found")
            return False
        
        df = pd.read_csv(metadata_path)
        metro_files = df[df['producer'].str.lower() == 'metro']
        
        print(f"📊 Found {len(metro_files)} Metro samples in dataset")
        
        loaded_count = 0
        
        for _, row in metro_files.iterrows():
            audio_path = os.path.join("dataset_12GB", row['file_path'])
            stem_type = row['stem_type'].lower()
            
            # Only load WAV files that actually exist
            if os.path.exists(audio_path) and audio_path.endswith('.wav'):
                try:
                    # Test if we can actually load this file
                    test_audio, test_sr = librosa.load(audio_path, sr=None, duration=0.1)
                    
                    if len(test_audio) > 0:
                        # Categorize the sample
                        category = self.categorize_sample(stem_type, os.path.basename(audio_path))
                        
                        if category:
                            self.metro_samples[category].append({
                                'path': audio_path,
                                'name': os.path.basename(audio_path),
                                'stem_type': stem_type
                            })
                            loaded_count += 1
                            
                            if loaded_count <= 10:  # Show first 10
                                print(f"  ✅ Loaded {category}: {os.path.basename(audio_path)}")
                
                except Exception as e:
                    # Skip files that can't be loaded
                    continue
        
        # Print summary
        for category, samples in self.metro_samples.items():
            if len(samples) > 0:
                print(f"📁 {category}: {len(samples)} real samples")
        
        return loaded_count > 0
    
    def categorize_sample(self, stem_type, filename):
        """Categorize sample based on stem type and filename"""
        stem_lower = stem_type.lower()
        file_lower = filename.lower()
        
        if any(word in stem_lower or word in file_lower for word in ['kick', 'bd']):
            return 'kicks'
        elif any(word in stem_lower or word in file_lower for word in ['snare', 'sd', 'clap']):
            return 'snares'
        elif any(word in stem_lower or word in file_lower for word in ['hi-hat', 'hihat', 'hh', 'hat']):
            return 'hihats'
        elif any(word in stem_lower or word in file_lower for word in ['808', 'bass', 'sub']):
            return '808s'
        elif any(word in stem_lower or word in file_lower for word in ['synth', 'lead', 'pad', 'chord']):
            return 'synths'
        elif any(word in stem_lower or word in file_lower for word in ['fx', 'riser', 'sweep']):
            return 'fx'
        else:
            # Default to synths for uncategorized musical elements
            return 'synths'
    
    def select_best_samples(self):
        """AI selects the best samples for a Metro beat"""
        print("🤖 AI selecting best Metro samples...")
        
        selected = {}
        
        # Priority order for Metro beats
        priorities = ['kicks', '808s', 'snares', 'hihats', 'synths']
        
        for category in priorities:
            if len(self.metro_samples[category]) > 0:
                # AI selects a good sample from each category
                sample = random.choice(self.metro_samples[category])
                selected[category] = sample
                print(f"  🎵 Selected {category}: {sample['name']}")
        
        return selected
    
    def load_sample_safely(self, sample_path):
        """Load a sample without corruption"""
        try:
            # Use pydub for safer loading
            audio_segment = AudioSegment.from_wav(sample_path)
            
            # Convert to numpy array
            samples = np.array(audio_segment.get_array_of_samples())
            
            # Handle stereo to mono if needed
            if audio_segment.channels == 2:
                samples = samples.reshape((-1, 2))
                samples = samples.mean(axis=1)
            
            # Normalize to [-1, 1]
            samples = samples.astype(np.float32) / 32768.0
            
            # Resample if needed
            if audio_segment.frame_rate != self.sample_rate:
                samples = librosa.resample(
                    samples, 
                    orig_sr=audio_segment.frame_rate, 
                    target_sr=self.sample_rate
                )
            
            return samples
            
        except Exception as e:
            print(f"  ⚠️ Could not load {sample_path}: {e}")
            # Return silence if loading fails
            return np.zeros(self.sample_rate // 4)
    
    def create_metro_beat(self, selected_samples, duration=4):
        """Create Metro beat using REAL samples"""
        print("🎵 Creating Metro beat with REAL samples...")
        
        total_samples = int(self.sample_rate * duration)
        final_beat = np.zeros(total_samples)
        
        # Metro beat pattern (in seconds)
        beat_interval = 0.5  # 120 BPM feel
        
        # Load and arrange each element
        for category, sample_info in selected_samples.items():
            print(f"  📂 Loading real sample: {sample_info['name']}")
            
            # Load the actual sample
            audio = self.load_sample_safely(sample_info['path'])
            
            if len(audio) == 0:
                continue
            
            # Arrange based on category
            if category == 'kicks':
                # Kicks on every beat
                for beat in range(int(duration / beat_interval)):
                    position = int(beat * beat_interval * self.sample_rate)
                    end_pos = min(position + len(audio), total_samples)
                    if end_pos > position:
                        final_beat[position:end_pos] += audio[:end_pos - position] * 0.8
            
            elif category == '808s':
                # 808s following kick pattern but sustained
                for beat in range(int(duration / beat_interval)):
                    if beat % 2 == 0:  # Every other beat
                        position = int(beat * beat_interval * self.sample_rate)
                        end_pos = min(position + len(audio), total_samples)
                        if end_pos > position:
                            final_beat[position:end_pos] += audio[:end_pos - position] * 0.7
            
            elif category == 'snares':
                # Snares on 2 and 4
                for beat in range(int(duration / beat_interval)):
                    if beat % 2 == 1:  # Off beats
                        position = int(beat * beat_interval * self.sample_rate)
                        end_pos = min(position + len(audio), total_samples)
                        if end_pos > position:
                            final_beat[position:end_pos] += audio[:end_pos - position] * 0.6
            
            elif category == 'hihats':
                # Hi-hats with Metro's signature pattern
                hihat_interval = beat_interval / 4  # 16th notes
                for hit in range(int(duration / hihat_interval)):
                    # Metro pattern: skip some for groove
                    if hit % 4 != 3:  # Skip every 4th for groove
                        position = int(hit * hihat_interval * self.sample_rate)
                        end_pos = min(position + len(audio), total_samples)
                        if end_pos > position:
                            final_beat[position:end_pos] += audio[:end_pos - position] * 0.4
            
            elif category == 'synths':
                # Synths as atmosphere
                # Loop throughout but quieter
                for start in range(0, total_samples, len(audio)):
                    end_pos = min(start + len(audio), total_samples)
                    if end_pos > start:
                        final_beat[start:end_pos] += audio[:end_pos - start] * 0.3
        
        # Final mixing and normalization
        if np.max(np.abs(final_beat)) > 0:
            final_beat = final_beat / np.max(np.abs(final_beat)) * 0.8
        
        # Ensure no clipping
        final_beat = np.clip(final_beat, -0.95, 0.95)
        
        return final_beat
    
    def save_beat_safely(self, audio, output_path):
        """Save beat without corruption"""
        try:
            # Convert to 16-bit PCM
            audio_16bit = (audio * 32767).astype(np.int16)
            
            # Use pydub for safe saving
            audio_segment = AudioSegment(
                audio_16bit.tobytes(),
                frame_rate=self.sample_rate,
                sample_width=2,
                channels=1
            )
            
            # Export as WAV
            audio_segment.export(output_path, format="wav")
            
            # Verify the saved file
            test_segment = AudioSegment.from_wav(output_path)
            if len(test_segment) > 0:
                print(f"✅ Beat saved successfully: {output_path}")
                return True
            else:
                print(f"❌ Saved file is empty")
                return False
                
        except Exception as e:
            print(f"❌ Error saving beat: {e}")
            return False

def main():
    print("🎵 Real Samples AI")
    print("🎯 Uses ACTUAL Metro samples from your dataset")
    print("=" * 60)
    
    # Create AI
    ai = RealMetroSamplesAI()
    
    # Load real Metro samples
    if not ai.load_real_metro_samples():
        print("❌ Failed to load Metro samples")
        return
    
    # AI selects best samples
    selected_samples = ai.select_best_samples()
    
    if not selected_samples:
        print("❌ No samples selected")
        return
    
    # Create beat with real samples
    beat = ai.create_metro_beat(selected_samples, duration=4)
    
    if beat is not None and len(beat) > 0:
        # Save without corruption
        output_path = "public/ai_generated_samples/metro_real_samples.wav"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        if ai.save_beat_safely(beat, output_path):
            # Create metadata
            metadata = {
                "filename": "metro_real_samples.wav",
                "producer": "metro",
                "stemType": "full",
                "duration": 4,
                "bpm": 120,
                "generated_by": "real_samples_ai",
                "real_samples_used": {
                    category: sample['name'] 
                    for category, sample in selected_samples.items()
                },
                "description": "Metro beat using ACTUAL samples from dataset with AI arrangement"
            }
            
            with open("public/ai_generated_samples/metro_real_samples.json", "w") as f:
                json.dump(metadata, f, indent=2)
            
            print(f"✅ Metro beat created with REAL samples!")
            print(f"📁 File: {output_path}")
            print(f"🎵 Real samples used:")
            for category, sample in selected_samples.items():
                print(f"    - {category}: {sample['name']}")
        else:
            print("❌ Failed to save beat")
    else:
        print("❌ Failed to create beat")

if __name__ == "__main__":
    main()


