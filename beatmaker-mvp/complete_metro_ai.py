#!/usr/bin/env python3
"""
Complete Metro AI
Uses REAL Metro samples including melodic elements for a complete beat
"""

import os
import pandas as pd
import numpy as np
import librosa
import soundfile as sf
import json
import random
from pydub import AudioSegment
import warnings
warnings.filterwarnings('ignore')

class CompleteMetroAI:
    """AI that creates COMPLETE Metro beats with all elements"""
    
    def __init__(self):
        self.metro_samples = {
            'kicks': [],
            'snares': [],
            'hihats': [],
            '808s': [],
            'melodies': [],  # Important: melodic elements
            'pads': [],      # Atmospheric pads
            'leads': [],     # Lead synths
            'chords': [],    # Chord progressions
            'fx': []
        }
        self.sample_rate = 44100
    
    def load_complete_metro_samples(self):
        """Load ALL Metro samples including melodic elements"""
        print("📂 Loading COMPLETE Metro sample set...")
        
        metadata_path = "dataset_12GB/metadata.csv"
        if not os.path.exists(metadata_path):
            print("❌ No metadata found")
            return False
        
        df = pd.read_csv(metadata_path)
        metro_files = df[df['producer'].str.lower() == 'metro']
        
        print(f"📊 Found {len(metro_files)} Metro samples in dataset")
        
        loaded_count = 0
        melodic_count = 0
        
        for _, row in metro_files.iterrows():
            audio_path = os.path.join("dataset_12GB", row['file_path'])
            stem_type = row['stem_type'].lower()
            
            if os.path.exists(audio_path) and audio_path.endswith('.wav'):
                try:
                    # Test load
                    test_audio, test_sr = librosa.load(audio_path, sr=None, duration=0.1)
                    
                    if len(test_audio) > 0:
                        # Enhanced categorization for melodic elements
                        category = self.categorize_complete_sample(stem_type, os.path.basename(audio_path))
                        
                        if category:
                            self.metro_samples[category].append({
                                'path': audio_path,
                                'name': os.path.basename(audio_path),
                                'stem_type': stem_type
                            })
                            loaded_count += 1
                            
                            # Track melodic elements
                            if category in ['melodies', 'pads', 'leads', 'chords']:
                                melodic_count += 1
                                if melodic_count <= 5:  # Show first 5 melodic
                                    print(f"  🎹 Loaded {category}: {os.path.basename(audio_path)}")
                            elif loaded_count <= 5:  # Show first 5 others
                                print(f"  ✅ Loaded {category}: {os.path.basename(audio_path)}")
                
                except Exception as e:
                    continue
        
        # Print summary with focus on melodic elements
        print("\n📊 Sample Summary:")
        for category, samples in self.metro_samples.items():
            if len(samples) > 0:
                emoji = "🎹" if category in ['melodies', 'pads', 'leads', 'chords'] else "🥁"
                print(f"{emoji} {category}: {len(samples)} samples")
        
        print(f"\n🎵 Total melodic samples: {melodic_count}")
        return loaded_count > 0
    
    def categorize_complete_sample(self, stem_type, filename):
        """Enhanced categorization including melodic elements"""
        stem_lower = stem_type.lower()
        file_lower = filename.lower()
        
        # Drums
        if any(word in stem_lower or word in file_lower for word in ['kick', 'bd']):
            return 'kicks'
        elif any(word in stem_lower or word in file_lower for word in ['snare', 'sd', 'clap']):
            return 'snares'
        elif any(word in stem_lower or word in file_lower for word in ['hi-hat', 'hihat', 'hh', 'hat']):
            return 'hihats'
        
        # Bass
        elif any(word in stem_lower or word in file_lower for word in ['808', 'bass', 'sub']):
            return '808s'
        
        # MELODIC ELEMENTS (Important!)
        elif any(word in stem_lower or word in file_lower for word in ['melody', 'melodic', 'piano', 'keys']):
            return 'melodies'
        elif any(word in stem_lower or word in file_lower for word in ['pad', 'atmosphere', 'ambient']):
            return 'pads'
        elif any(word in stem_lower or word in file_lower for word in ['lead', 'pluck', 'arp']):
            return 'leads'
        elif any(word in stem_lower or word in file_lower for word in ['chord', 'harmony', 'progression']):
            return 'chords'
        elif any(word in stem_lower or word in file_lower for word in ['synth', 'guitar', 'string', 'brass']):
            # General synths/instruments go to melodies
            return 'melodies'
        
        # FX
        elif any(word in stem_lower or word in file_lower for word in ['fx', 'riser', 'sweep', 'impact']):
            return 'fx'
        
        # Default melodic for uncategorized musical elements
        else:
            return 'melodies'
    
    def select_complete_samples(self):
        """AI selects samples for a COMPLETE beat"""
        print("\n🤖 AI selecting samples for COMPLETE Metro beat...")
        
        selected = {}
        
        # Essential drums and bass
        essentials = ['kicks', '808s', 'snares', 'hihats']
        for category in essentials:
            if len(self.metro_samples[category]) > 0:
                sample = random.choice(self.metro_samples[category])
                selected[category] = sample
                print(f"  🥁 Selected {category}: {sample['name']}")
        
        # IMPORTANT: Select melodic elements
        melodic_categories = ['melodies', 'pads', 'leads', 'chords']
        melodic_selected = False
        
        for category in melodic_categories:
            if len(self.metro_samples[category]) > 0:
                sample = random.choice(self.metro_samples[category])
                selected[category] = sample
                print(f"  🎹 Selected {category}: {sample['name']}")
                melodic_selected = True
                break  # Use one main melodic element to avoid clutter
        
        # If no specific melodic category, try to find any synth
        if not melodic_selected:
            print("  ⚠️ No melodic samples found in specific categories")
            # Try to find anything that might be melodic
            for category in self.metro_samples:
                if category not in essentials and len(self.metro_samples[category]) > 0:
                    sample = random.choice(self.metro_samples[category])
                    selected['melody'] = sample
                    print(f"  🎵 Selected fallback melody: {sample['name']}")
                    break
        
        return selected
    
    def load_sample_safely(self, sample_path):
        """Load sample without corruption"""
        try:
            audio_segment = AudioSegment.from_wav(sample_path)
            
            # Convert to numpy
            samples = np.array(audio_segment.get_array_of_samples())
            
            # Handle stereo
            if audio_segment.channels == 2:
                samples = samples.reshape((-1, 2))
                samples = samples.mean(axis=1)
            
            # Normalize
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
            return np.zeros(self.sample_rate // 4)
    
    def create_complete_metro_beat(self, selected_samples, duration=4):
        """Create COMPLETE Metro beat with all elements"""
        print("\n🎵 Creating COMPLETE Metro beat...")
        
        total_samples = int(self.sample_rate * duration)
        final_beat = np.zeros(total_samples)
        
        beat_interval = 0.5  # 120 BPM
        
        # Process each element
        for category, sample_info in selected_samples.items():
            print(f"  📂 Adding {category}: {sample_info['name']}")
            
            audio = self.load_sample_safely(sample_info['path'])
            
            if len(audio) == 0:
                continue
            
            # Drums
            if category == 'kicks':
                for beat in range(int(duration / beat_interval)):
                    position = int(beat * beat_interval * self.sample_rate)
                    end_pos = min(position + len(audio), total_samples)
                    if end_pos > position:
                        final_beat[position:end_pos] += audio[:end_pos - position] * 0.8
            
            elif category == '808s':
                for beat in range(int(duration / beat_interval)):
                    if beat % 2 == 0:
                        position = int(beat * beat_interval * self.sample_rate)
                        end_pos = min(position + len(audio), total_samples)
                        if end_pos > position:
                            final_beat[position:end_pos] += audio[:end_pos - position] * 0.7
            
            elif category == 'snares':
                for beat in range(int(duration / beat_interval)):
                    if beat % 2 == 1:
                        position = int(beat * beat_interval * self.sample_rate)
                        end_pos = min(position + len(audio), total_samples)
                        if end_pos > position:
                            final_beat[position:end_pos] += audio[:end_pos - position] * 0.6
            
            elif category == 'hihats':
                hihat_interval = beat_interval / 4
                for hit in range(int(duration / hihat_interval)):
                    if hit % 4 != 3:
                        position = int(hit * hihat_interval * self.sample_rate)
                        end_pos = min(position + len(audio), total_samples)
                        if end_pos > position:
                            final_beat[position:end_pos] += audio[:end_pos - position] * 0.3
            
            # MELODIC ELEMENTS (Important!)
            elif category in ['melodies', 'pads', 'leads', 'chords', 'melody']:
                print(f"    🎹 Adding melodic element: {category}")
                
                # Loop the melodic element throughout
                # Make it more prominent so it's audible
                for start in range(0, total_samples, len(audio)):
                    end_pos = min(start + len(audio), total_samples)
                    if end_pos > start:
                        # Higher volume for melodic elements
                        final_beat[start:end_pos] += audio[:end_pos - start] * 0.6
                
                # Also add a stronger version at key points
                if len(audio) < total_samples // 2:
                    # Add at beginning
                    final_beat[:len(audio)] += audio * 0.3
                    # Add at middle
                    mid_point = total_samples // 2
                    final_beat[mid_point:mid_point + len(audio)] += audio * 0.3
        
        # Final mix
        if np.max(np.abs(final_beat)) > 0:
            final_beat = final_beat / np.max(np.abs(final_beat)) * 0.85
        
        final_beat = np.clip(final_beat, -0.95, 0.95)
        
        return final_beat
    
    def save_beat_safely(self, audio, output_path):
        """Save beat without corruption"""
        try:
            audio_16bit = (audio * 32767).astype(np.int16)
            
            audio_segment = AudioSegment(
                audio_16bit.tobytes(),
                frame_rate=self.sample_rate,
                sample_width=2,
                channels=1
            )
            
            audio_segment.export(output_path, format="wav")
            
            # Verify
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
    print("🎵 Complete Metro AI")
    print("🎯 Creates COMPLETE beats with drums, bass, AND melodies")
    print("=" * 60)
    
    # Create AI
    ai = CompleteMetroAI()
    
    # Load complete sample set
    if not ai.load_complete_metro_samples():
        print("❌ Failed to load Metro samples")
        return
    
    # Select samples for complete beat
    selected_samples = ai.select_complete_samples()
    
    if not selected_samples:
        print("❌ No samples selected")
        return
    
    # Create complete beat
    beat = ai.create_complete_metro_beat(selected_samples, duration=4)
    
    if beat is not None and len(beat) > 0:
        # Save
        output_path = "public/ai_generated_samples/metro_complete_beat.wav"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        if ai.save_beat_safely(beat, output_path):
            # Metadata
            metadata = {
                "filename": "metro_complete_beat.wav",
                "producer": "metro",
                "stemType": "full",
                "duration": 4,
                "bpm": 120,
                "generated_by": "complete_metro_ai",
                "real_samples_used": {
                    category: sample['name'] 
                    for category, sample in selected_samples.items()
                },
                "description": "COMPLETE Metro beat with drums, bass, AND melodic elements from real samples"
            }
            
            with open("public/ai_generated_samples/metro_complete_beat.json", "w") as f:
                json.dump(metadata, f, indent=2)
            
            print(f"\n✅ COMPLETE Metro beat created!")
            print(f"📁 File: {output_path}")
            print(f"🎵 Real samples used:")
            for category, sample in selected_samples.items():
                emoji = "🎹" if category in ['melodies', 'pads', 'leads', 'chords', 'melody'] else "🥁"
                print(f"    {emoji} {category}: {sample['name']}")
        else:
            print("❌ Failed to save beat")
    else:
        print("❌ Failed to create beat")

if __name__ == "__main__":
    main()


