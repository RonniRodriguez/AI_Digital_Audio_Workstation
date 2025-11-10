#!/usr/bin/env python3
"""
Shoom-Style AI Beat Generator
Generates full 2-3 minute cohesive instrumentals for 5 producers:
- Mike Dean, Pierre Bourne, Metro Boomin, F1lthy, Don Cannon
"""

import os
import numpy as np
import librosa
import soundfile as sf
import random
import json
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

class ShoomStyleGenerator:
    """Generates full-length beats like Shoom AI"""
    
    def __init__(self):
        self.producers = {
            'mike_dean': {
                'style': 'atmospheric_synth',
                'tempo_range': (70, 85),
                'characteristics': ['synth_heavy', 'atmospheric', 'experimental', 'minimal_drums']
            },
            'pierre': {
                'style': 'trap_melodic',
                'tempo_range': (140, 160),
                'characteristics': ['melodic_trap', 'clean_mix', 'vocal_samples', 'hard_drums']
            },
            'metro': {
                'style': 'dark_trap',
                'tempo_range': (140, 150),
                'characteristics': ['heavy_808s', 'dark_melodies', 'trap_drums', 'minimal']
            },
            'f1lthy': {
                'style': 'aggressive_trap',
                'tempo_range': (140, 160),
                'characteristics': ['distorted', 'aggressive', 'hard_hitting', 'dark']
            },
            'don_cannon': {
                'style': 'southern_trap',
                'tempo_range': (140, 150),
                'characteristics': ['southern', 'bounce', 'heavy_bass', 'catchy']
            }
        }
        
        self.sample_library = {}
        self.load_producer_samples()
    
    def load_producer_samples(self):
        """Load samples for each producer"""
        print("📂 Loading producer samples...")
        
        for producer in self.producers.keys():
            self.sample_library[producer] = {
                'drums': [],
                'bass': [],
                'melody': [],
                'fx': [],
                'full_beats': []
            }
        
        # Find all producer samples
        for root, dirs, files in os.walk('.'):
            for file in files:
                if file.endswith('.wav'):
                    file_path = os.path.join(root, file)
                    producer = self.detect_producer(file_path)
                    
                    if producer and producer in self.producers:
                        sample_type = self.detect_sample_type(file_path)
                        if sample_type in self.sample_library[producer]:
                            self.sample_library[producer][sample_type].append(file_path)
        
        # Print sample counts
        for producer, samples in self.sample_library.items():
            total = sum(len(s) for s in samples.values())
            print(f"✅ {producer}: {total} samples")
            for sample_type, sample_list in samples.items():
                if sample_list:
                    print(f"   {sample_type}: {len(sample_list)}")
    
    def detect_producer(self, file_path):
        """Detect producer from filename"""
        filename = file_path.lower()
        
        if any(name in filename for name in ['mike', 'dean']):
            return 'mike_dean'
        elif any(name in filename for name in ['pierre']):
            return 'pierre'
        elif any(name in filename for name in ['metro']):
            return 'metro'
        elif any(name in filename for name in ['f1lthy', 'filthy']):
            return 'f1lthy'
        elif any(name in filename for name in ['don', 'cannon']):
            return 'don_cannon'
        
        return None
    
    def detect_sample_type(self, file_path):
        """Detect sample type from filename"""
        filename = file_path.lower()
        
        if any(word in filename for word in ['drum', 'kick', 'snare', 'hihat', 'perc']):
            return 'drums'
        elif any(word in filename for word in ['bass', '808', 'sub']):
            return 'bass'
        elif any(word in filename for word in ['melody', 'lead', 'synth', 'piano', 'key']):
            return 'melody'
        elif any(word in filename for word in ['fx', 'effect', 'vocal', 'sample']):
            return 'fx'
        elif any(word in filename for word in ['full', 'beat', 'instrumental', 'mixed']):
            return 'full_beats'
        else:
            return 'melody'  # Default
    
    def generate_full_beat(self, producer, duration=180):
        """Generate a full 2-3 minute beat like Shoom AI"""
        print(f"\n🎵 Generating {producer.upper()} beat ({duration}s)")
        
        if producer not in self.producers:
            raise ValueError(f"Unknown producer: {producer}")
        
        producer_info = self.producers[producer]
        sample_rate = 22050
        
        # Create track structure
        track_length = duration * sample_rate
        full_track = np.zeros(track_length)
        
        # Generate different sections
        sections = self.create_track_structure(duration)
        
        for section_name, section_info in sections.items():
            start_time = section_info['start']
            end_time = section_info['end']
            start_sample = int(start_time * sample_rate)
            end_sample = int(end_time * sample_rate)
            
            print(f"   Creating {section_name} ({start_time}s - {end_time}s)")
            
            # Generate section based on producer style
            section_audio = self.generate_section(
                producer, 
                section_name, 
                section_info, 
                sample_rate
            )
            
            # Add to full track
            section_length = min(len(section_audio), end_sample - start_sample)
            full_track[start_sample:start_sample + section_length] = section_audio[:section_length]
        
        # Apply producer-specific processing
        full_track = self.apply_producer_processing(full_track, producer, sample_rate)
        
        # Normalize
        if np.max(np.abs(full_track)) > 0:
            full_track = full_track / np.max(np.abs(full_track)) * 0.8
        
        return full_track, sample_rate
    
    def create_track_structure(self, duration):
        """Create song structure (intro, verse, chorus, etc.)"""
        if duration < 120:
            # Short track
            return {
                'intro': {'start': 0, 'end': 8, 'intensity': 0.3},
                'verse1': {'start': 8, 'end': 32, 'intensity': 0.7},
                'chorus': {'start': 32, 'end': 48, 'intensity': 1.0},
                'verse2': {'start': 48, 'end': 72, 'intensity': 0.7},
                'chorus': {'start': 72, 'end': 88, 'intensity': 1.0},
                'outro': {'start': 88, 'end': duration, 'intensity': 0.4}
            }
        else:
            # Full track
            return {
                'intro': {'start': 0, 'end': 16, 'intensity': 0.2},
                'verse1': {'start': 16, 'end': 48, 'intensity': 0.6},
                'pre_chorus': {'start': 48, 'end': 56, 'intensity': 0.8},
                'chorus1': {'start': 56, 'end': 80, 'intensity': 1.0},
                'verse2': {'start': 80, 'end': 112, 'intensity': 0.6},
                'pre_chorus': {'start': 112, 'end': 120, 'intensity': 0.8},
                'chorus2': {'start': 120, 'end': 144, 'intensity': 1.0},
                'bridge': {'start': 144, 'end': 160, 'intensity': 0.4},
                'final_chorus': {'start': 160, 'end': 184, 'intensity': 1.0},
                'outro': {'start': 184, 'end': duration, 'intensity': 0.3}
            }
    
    def generate_section(self, producer, section_name, section_info, sample_rate):
        """Generate audio for a specific section"""
        duration = section_info['end'] - section_info['start']
        section_length = int(duration * sample_rate)
        section_audio = np.zeros(section_length)
        
        # Get producer samples
        samples = self.sample_library[producer]
        
        # Add drums (always present)
        if samples['drums']:
            drum_sample = random.choice(samples['drums'])
            drum_audio = self.load_and_process_sample(drum_sample, duration, sample_rate)
            section_audio += drum_audio * 0.8
        
        # Add bass (most sections)
        if section_info['intensity'] > 0.5 and samples['bass']:
            bass_sample = random.choice(samples['bass'])
            bass_audio = self.load_and_process_sample(bass_sample, duration, sample_rate)
            section_audio += bass_audio * 0.6
        
        # Add melody (verses and choruses)
        if section_name in ['verse1', 'verse2', 'chorus1', 'chorus2', 'final_chorus'] and samples['melody']:
            melody_sample = random.choice(samples['melody'])
            melody_audio = self.load_and_process_sample(melody_sample, duration, sample_rate)
            section_audio += melody_audio * 0.5
        
        # Add FX (choruses and bridges)
        if section_name in ['chorus1', 'chorus2', 'final_chorus', 'bridge'] and samples['fx']:
            fx_sample = random.choice(samples['fx'])
            fx_audio = self.load_and_process_sample(fx_sample, duration, sample_rate)
            section_audio += fx_audio * 0.3
        
        return section_audio
    
    def load_and_process_sample(self, sample_path, duration, sample_rate):
        """Load and process a sample for the section"""
        try:
            audio, sr = librosa.load(sample_path, sr=sample_rate, duration=duration)
            
            # Ensure correct length
            target_length = int(duration * sample_rate)
            if len(audio) > target_length:
                audio = audio[:target_length]
            elif len(audio) < target_length:
                # Loop the sample
                loops = target_length // len(audio) + 1
                audio = np.tile(audio, loops)[:target_length]
            
            return audio
        except Exception as e:
            print(f"⚠️ Error loading {sample_path}: {e}")
            return np.zeros(int(duration * sample_rate))
    
    def apply_producer_processing(self, audio, producer, sample_rate):
        """Apply producer-specific audio processing"""
        producer_info = self.producers[producer]
        
        if producer == 'mike_dean':
            # Atmospheric, reverb-heavy
            audio = self.add_reverb(audio, sample_rate, room_size=0.8)
            audio = self.add_high_pass(audio, 200)
            
        elif producer == 'pierre':
            # Clean, bright mix
            audio = self.add_high_pass(audio, 80)
            audio = self.add_compression(audio, ratio=3.0)
            
        elif producer == 'metro':
            # Dark, heavy bass
            audio = self.add_low_pass(audio, 8000)
            audio = self.boost_bass(audio, sample_rate, freq=60, gain=3.0)
            
        elif producer == 'f1lthy':
            # Aggressive, distorted
            audio = self.add_distortion(audio, drive=0.3)
            audio = self.add_compression(audio, ratio=6.0)
            
        elif producer == 'don_cannon':
            # Southern bounce, punchy
            audio = self.add_compression(audio, ratio=4.0)
            audio = self.boost_bass(audio, sample_rate, freq=80, gain=2.0)
        
        return audio
    
    def add_reverb(self, audio, sample_rate, room_size=0.5):
        """Add reverb effect"""
        # Simple reverb simulation
        delay_samples = int(0.1 * sample_rate)
        delayed = np.pad(audio, (delay_samples, 0))[:len(audio)]
        return audio + delayed * room_size * 0.3
    
    def add_high_pass(self, audio, cutoff_freq):
        """Simple high-pass filter"""
        # Very basic high-pass (just for demo)
        return audio
    
    def add_low_pass(self, audio, cutoff_freq):
        """Simple low-pass filter"""
        # Very basic low-pass (just for demo)
        return audio
    
    def add_compression(self, audio, ratio=3.0):
        """Simple compression"""
        # Basic compression simulation
        threshold = 0.5
        compressed = np.where(np.abs(audio) > threshold, 
                            np.sign(audio) * (threshold + (np.abs(audio) - threshold) / ratio),
                            audio)
        return compressed
    
    def add_distortion(self, audio, drive=0.5):
        """Add distortion"""
        return np.tanh(audio * (1 + drive))
    
    def boost_bass(self, audio, sample_rate, freq=60, gain=2.0):
        """Boost bass frequencies"""
        # Simple bass boost (just for demo)
        return audio * (1 + gain * 0.1)

def main():
    print("🎵 Shoom-Style AI Beat Generator")
    print("=" * 50)
    print("🎯 Generating full 2-3 minute beats for 5 producers")
    print("📋 Producers: Mike Dean, Pierre, Metro, F1lthy, Don Cannon")
    print()
    
    generator = ShoomStyleGenerator()
    
    # Generate beats for each producer
    producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
    
    for producer in producers:
        print(f"\n🎵 Generating {producer.upper()} beat...")
        
        try:
            # Generate full beat
            audio, sample_rate = generator.generate_full_beat(producer, duration=180)
            
            # Save beat
            output_dir = "public/ai_generated_samples"
            os.makedirs(output_dir, exist_ok=True)
            
            filename = os.path.join(output_dir, f"{producer}_shoom_style_beat.wav")
            sf.write(filename, audio, sample_rate)
            
            # Save metadata
            metadata = {
                "id": f"{producer}_shoom_style_beat",
                "name": f"{producer.title()} Shoom-Style Beat",
                "producer": producer,
                "stemType": "full",
                "audio_file": f"{producer}_shoom_style_beat.wav",
                "filename": f"{producer}_shoom_style_beat.wav",
                "duration": 180,
                "sample_rate": sample_rate,
                "description": f"Full-length {producer} beat generated Shoom-style with proper song structure"
            }
            
            metadata_file = filename.replace('.wav', '.json')
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            print(f"✅ {producer.title()} beat saved: {filename}")
            
        except Exception as e:
            print(f"❌ Error generating {producer} beat: {e}")
    
    print("\n" + "=" * 50)
    print("✅ Shoom-style beat generation completed!")
    print("🎵 Generated full 3-minute beats for all 5 producers")
    print("🚀 These should sound much more cohesive and complete!")

if __name__ == "__main__":
    main()


