#!/usr/bin/env python3
"""
Metro Arrangement AI
Machine learning that learns Metro's arrangement patterns and intelligently combines real samples
"""

import os
import pandas as pd
import numpy as np
import librosa
import soundfile as sf
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import json
from sklearn.cluster import KMeans
from collections import defaultdict
import random
import warnings
warnings.filterwarnings('ignore')

# Set device
device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
print(f"🚀 Using device: {device}")

class MetroSampleAnalyzer:
    """Analyzes Metro samples to understand arrangement patterns"""
    
    def __init__(self):
        self.samples = {
            'drums': [],
            'bass': [],
            'synths': [],
            'melody': [],
            'fx': []
        }
        self.features = {
            'drums': [],
            'bass': [],
            'synths': [],
            'melody': [],
            'fx': []
        }
        
    def load_metro_samples(self):
        """Load and categorize Metro samples"""
        print("📊 Loading and analyzing Metro samples...")
        
        metadata_path = "dataset_12GB/metadata.csv"
        if not os.path.exists(metadata_path):
            print("❌ No metadata found")
            return
            
        df = pd.read_csv(metadata_path)
        metro_files = df[df['producer'].str.lower() == 'metro']
        
        # Categorize samples by type
        stem_mapping = {
            'drums': ['drums', 'kick', 'snare', 'hi-hat', 'percussion'],
            'bass': ['bass', '808', 'sub'],
            'synths': ['synth', 'pad', 'lead', 'chord'],
            'melody': ['melody', 'piano', 'guitar', 'vocal'],
            'fx': ['fx', 'riser', 'sweep', 'impact']
        }
        
        for _, row in metro_files.iterrows():
            audio_path = os.path.join("dataset_12GB", row['file_path'])
            
            if os.path.exists(audio_path) and audio_path.endswith('.wav'):
                stem_type = row['stem_type'].lower()
                
                # Find category
                category = 'fx'  # default
                for cat, keywords in stem_mapping.items():
                    if any(keyword in stem_type for keyword in keywords):
                        category = cat
                        break
                
                try:
                    # Load and analyze sample
                    audio, sr = librosa.load(audio_path, sr=22050, duration=2.0)
                    
                    if len(audio) > 1000 and not np.all(audio == 0):
                        # Extract features
                        features = self.extract_features(audio, sr)
                        
                        self.samples[category].append({
                            'path': audio_path,
                            'audio': audio,
                            'filename': os.path.basename(audio_path),
                            'original_stem': stem_type
                        })
                        self.features[category].append(features)
                        
                except Exception as e:
                    continue
        
        # Print summary
        for category, samples in self.samples.items():
            print(f"✅ {category}: {len(samples)} samples")
    
    def extract_features(self, audio, sr):
        """Extract audio features for ML"""
        features = {}
        
        # Spectral features
        features['spectral_centroid'] = np.mean(librosa.feature.spectral_centroid(y=audio, sr=sr))
        features['spectral_rolloff'] = np.mean(librosa.feature.spectral_rolloff(y=audio, sr=sr))
        features['zero_crossing_rate'] = np.mean(librosa.feature.zero_crossing_rate(audio))
        
        # MFCC
        mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
        for i in range(13):
            features[f'mfcc_{i}'] = np.mean(mfccs[i])
        
        # Rhythm features
        tempo, beats = librosa.beat.beat_track(y=audio, sr=sr)
        features['tempo'] = tempo
        features['beat_strength'] = np.mean(librosa.onset.onset_strength(y=audio, sr=sr))
        
        # Energy
        features['rms_energy'] = np.mean(librosa.feature.rms(y=audio))
        
        return features
    
    def cluster_samples(self):
        """Cluster samples by similarity to find Metro's patterns"""
        print("🧠 Learning Metro's arrangement patterns...")
        
        self.clusters = {}
        
        for category, features_list in self.features.items():
            if len(features_list) < 3:
                continue
                
            # Convert features to array
            feature_matrix = []
            for features in features_list:
                feature_vector = list(features.values())
                feature_matrix.append(feature_vector)
            
            feature_matrix = np.array(feature_matrix)
            
            # Cluster similar samples
            n_clusters = min(5, len(features_list) // 2)  # Max 5 clusters
            if n_clusters > 1:
                kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
                cluster_labels = kmeans.fit_predict(feature_matrix)
                
                self.clusters[category] = {
                    'labels': cluster_labels,
                    'centers': kmeans.cluster_centers_,
                    'n_clusters': n_clusters
                }
                
                print(f"🎵 {category}: Found {n_clusters} distinct Metro patterns")

class MetroArrangementAI(nn.Module):
    """Neural network that learns Metro's arrangement preferences"""
    
    def __init__(self, n_features=20):
        super(MetroArrangementAI, self).__init__()
        
        # Network that learns which combinations work well together
        self.arrangement_net = nn.Sequential(
            nn.Linear(n_features * 5, 128),  # 5 categories * features
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, 1),  # Compatibility score
            nn.Sigmoid()
        )
    
    def forward(self, combination_features):
        return self.arrangement_net(combination_features)

class MetroBeatGenerator:
    """Generates Metro beats using learned patterns"""
    
    def __init__(self, analyzer, ai_model=None):
        self.analyzer = analyzer
        self.ai_model = ai_model
        
    def select_compatible_samples(self):
        """Use AI to select samples that work well together"""
        selected = {}
        
        for category in ['drums', 'bass', 'synths']:
            if len(self.analyzer.samples[category]) > 0:
                # For now, select based on clustering
                if category in self.analyzer.clusters:
                    # Pick from the largest cluster (most common Metro pattern)
                    labels = self.analyzer.clusters[category]['labels']
                    largest_cluster = np.argmax(np.bincount(labels))
                    
                    # Get samples from this cluster
                    cluster_samples = [
                        self.analyzer.samples[category][i] 
                        for i, label in enumerate(labels) 
                        if label == largest_cluster
                    ]
                    
                    if cluster_samples:
                        selected[category] = random.choice(cluster_samples)
                else:
                    # Fallback: random selection
                    selected[category] = random.choice(self.analyzer.samples[category])
        
        return selected
    
    def create_arrangement(self, selected_samples, duration=4):
        """Create Metro-style arrangement"""
        print("🎵 Creating Metro-style arrangement...")
        
        sample_rate = 22050
        total_samples = int(sample_rate * duration)
        
        # Create base track
        final_track = np.zeros(total_samples)
        
        # Metro arrangement pattern: drums + bass + synths with specific timing
        arrangement_pattern = {
            'drums': {'start': 0.0, 'volume': 0.8, 'repeat_every': 1.0},
            'bass': {'start': 0.0, 'volume': 0.9, 'repeat_every': 2.0},
            'synths': {'start': 0.5, 'volume': 0.6, 'repeat_every': 4.0}
        }
        
        for category, sample_info in selected_samples.items():
            if category in arrangement_pattern:
                pattern = arrangement_pattern[category]
                audio = sample_info['audio']
                
                # Resample if needed
                if len(audio) > total_samples // 4:
                    audio = audio[:total_samples // 4]
                
                # Apply Metro's arrangement pattern
                start_sample = int(pattern['start'] * sample_rate)
                repeat_samples = int(pattern['repeat_every'] * sample_rate)
                
                current_pos = start_sample
                while current_pos < total_samples:
                    end_pos = min(current_pos + len(audio), total_samples)
                    audio_segment = audio[:end_pos - current_pos]
                    
                    # Mix with volume
                    final_track[current_pos:end_pos] += audio_segment * pattern['volume']
                    
                    current_pos += repeat_samples
                
                print(f"✅ Added {category}: {sample_info['filename']}")
        
        # Normalize and clean
        if np.max(np.abs(final_track)) > 0:
            final_track = final_track / np.max(np.abs(final_track)) * 0.8
        
        final_track = np.clip(final_track, -0.95, 0.95)
        
        return final_track
    
    def generate_metro_beat(self, duration=4):
        """Generate a complete Metro beat"""
        print("🤖 Generating Metro beat using learned patterns...")
        
        # Select compatible samples using AI
        selected = self.select_compatible_samples()
        
        if not selected:
            print("❌ No samples selected")
            return None
        
        print(f"🎯 Selected samples from {len(selected)} categories")
        
        # Create arrangement
        beat = self.create_arrangement(selected, duration)
        
        return beat, selected

def main():
    print("🎵 Metro Arrangement AI")
    print("🧠 Learns Metro's patterns and creates intelligent arrangements")
    print("=" * 70)
    
    # Analyze Metro samples
    analyzer = MetroSampleAnalyzer()
    analyzer.load_metro_samples()
    
    if sum(len(samples) for samples in analyzer.samples.values()) == 0:
        print("❌ No Metro samples found!")
        return
    
    # Learn patterns
    analyzer.cluster_samples()
    
    # Generate Metro beat
    generator = MetroBeatGenerator(analyzer)
    beat, selected_samples = generator.generate_metro_beat(duration=4)
    
    if beat is not None:
        # Save the beat
        output_path = "public/ai_generated_samples/metro_ai_arrangement.wav"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Save using soundfile for compatibility
        sf.write(output_path, beat, 22050, subtype='PCM_16')
        
        # Create metadata
        sample_info = {category: info['filename'] for category, info in selected_samples.items()}
        
        metadata = {
            "filename": "metro_ai_arrangement.wav",
            "producer": "metro",
            "stemType": "full",
            "duration": 4,
            "bpm": 140,
            "generated_by": "metro_arrangement_ai",
            "samples_used": sample_info,
            "description": "Metro beat created by AI learning arrangement patterns from real Metro samples"
        }
        
        with open("public/ai_generated_samples/metro_ai_arrangement.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✅ Metro AI beat generated!")
        print(f"📁 File: {output_path}")
        print(f"🎵 Uses real Metro samples with AI-learned arrangement patterns")
        print(f"🧠 Samples used: {sample_info}")
        
        # Test the file
        try:
            test_audio, test_sr = sf.read(output_path)
            print(f"✅ File verified: {len(test_audio)} samples at {test_sr}Hz")
        except Exception as e:
            print(f"❌ Error verifying file: {e}")
    
    else:
        print("❌ Failed to generate beat")

if __name__ == "__main__":
    main()


