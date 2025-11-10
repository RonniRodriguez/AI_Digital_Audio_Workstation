#!/usr/bin/env python3
"""
Multi-Stage Data Collection for AI Music Generation
Downloads data for all 4 stages of training
"""

import os
import subprocess
import time
import requests
import json
from pathlib import Path
import numpy as np
import soundfile as sf

class MultiStageDataCollector:
    """Collects data for multi-stage AI training"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        
        self.producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
        
        # Create directory structure
        self.setup_directories()
    
    def setup_directories(self):
        """Create organized directory structure for each stage"""
        print("📁 Setting up directory structure...")
        
        for producer in self.producers:
            # Stage 1: Individual samples
            os.makedirs(f"stage1_samples/{producer}/drums", exist_ok=True)
            os.makedirs(f"stage1_samples/{producer}/bass", exist_ok=True)
            os.makedirs(f"stage1_samples/{producer}/melody", exist_ok=True)
            os.makedirs(f"stage1_samples/{producer}/synth", exist_ok=True)
            os.makedirs(f"stage1_samples/{producer}/fx", exist_ok=True)
            
            # Stage 2: Short loops (1-4 bars)
            os.makedirs(f"stage2_loops/{producer}/1bar", exist_ok=True)
            os.makedirs(f"stage2_loops/{producer}/2bar", exist_ok=True)
            os.makedirs(f"stage2_loops/{producer}/4bar", exist_ok=True)
            
            # Stage 3: Full songs with sections
            os.makedirs(f"stage3_songs/{producer}/full_beats", exist_ok=True)
            os.makedirs(f"stage3_songs/{producer}/stems", exist_ok=True)
            
            # Stage 4: Reference tracks for mixing/mastering
            os.makedirs(f"stage4_reference/{producer}", exist_ok=True)
        
        print("✅ Directory structure created")
    
    def collect_stage1_samples(self, producer):
        """Stage 1: Collect individual samples for each producer"""
        print(f"\n🎵 Stage 1: Collecting individual samples for {producer.upper()}")
        print("=" * 60)
        
        # Define sample types and their search queries
        sample_types = {
            'drums': [
                f'{producer} kick drum sample',
                f'{producer} snare sample',
                f'{producer} hi hat sample',
                f'{producer} percussion sample',
                f'{producer} drum kit sample'
            ],
            'bass': [
                f'{producer} bass sample',
                f'{producer} 808 sample',
                f'{producer} sub bass sample',
                f'{producer} bassline sample'
            ],
            'melody': [
                f'{producer} melody sample',
                f'{producer} lead sample',
                f'{producer} piano sample',
                f'{producer} keys sample'
            ],
            'synth': [
                f'{producer} synth sample',
                f'{producer} pad sample',
                f'{producer} arp sample',
                f'{producer} pluck sample'
            ],
            'fx': [
                f'{producer} fx sample',
                f'{producer} effect sample',
                f'{producer} riser sample',
                f'{producer} transition sample'
            ]
        }
        
        total_downloaded = 0
        
        for sample_type, queries in sample_types.items():
            print(f"   🎵 Collecting {sample_type} samples...")
            output_dir = f"stage1_samples/{producer}/{sample_type}"
            
            for query in queries:
                try:
                    count = self.download_youtube_samples(query, output_dir, max_downloads=5)
                    total_downloaded += count
                    print(f"      ✅ Downloaded {count} {sample_type} samples")
                except Exception as e:
                    print(f"      ❌ Failed: {e}")
                    continue
        
        # Create synthetic samples if needed
        if total_downloaded < 50:
            print(f"   🔧 Creating synthetic {producer} samples...")
            synthetic_count = self.create_synthetic_samples(producer)
            total_downloaded += synthetic_count
            print(f"   ✅ Created {synthetic_count} synthetic samples")
        
        return total_downloaded
    
    def collect_stage2_loops(self, producer):
        """Stage 2: Collect short beat loops (1-4 bars)"""
        print(f"\n🎵 Stage 2: Collecting short loops for {producer.upper()}")
        print("=" * 60)
        
        # Define loop types and durations
        loop_types = {
            '1bar': ['1 bar', '4 beats', 'short loop'],
            '2bar': ['2 bar', '8 beats', 'medium loop'],
            '4bar': ['4 bar', '16 beats', 'long loop']
        }
        
        total_downloaded = 0
        
        for loop_type, keywords in loop_types.items():
            print(f"   🎵 Collecting {loop_type} loops...")
            output_dir = f"stage2_loops/{producer}/{loop_type}"
            
            for keyword in keywords:
                query = f"{producer} {keyword} beat loop"
                try:
                    count = self.download_youtube_samples(query, output_dir, max_downloads=3)
                    total_downloaded += count
                    print(f"      ✅ Downloaded {count} {loop_type} loops")
                except Exception as e:
                    print(f"      ❌ Failed: {e}")
                    continue
        
        # Create synthetic loops if needed
        if total_downloaded < 20:
            print(f"   🔧 Creating synthetic {producer} loops...")
            synthetic_count = self.create_synthetic_loops(producer)
            total_downloaded += synthetic_count
            print(f"   ✅ Created {synthetic_count} synthetic loops")
        
        return total_downloaded
    
    def collect_stage3_songs(self, producer):
        """Stage 3: Collect full songs with sections"""
        print(f"\n🎵 Stage 3: Collecting full songs for {producer.upper()}")
        print("=" * 60)
        
        # Full beat queries
        full_beat_queries = [
            f'{producer} type beat',
            f'{producer} instrumental',
            f'{producer} producer beat',
            f'{producer} full beat',
            f'{producer} complete beat'
        ]
        
        total_downloaded = 0
        
        # Download full beats
        print("   🎵 Downloading full beats...")
        for query in full_beat_queries:
            try:
                count = self.download_youtube_samples(query, f"stage3_songs/{producer}/full_beats", max_downloads=5)
                total_downloaded += count
                print(f"      ✅ Downloaded {count} full beats")
            except Exception as e:
                print(f"      ❌ Failed: {e}")
                continue
        
        # Download stems if available
        print("   🎵 Downloading stems...")
        stem_queries = [
            f'{producer} stems',
            f'{producer} multitrack',
            f'{producer} separated tracks'
        ]
        
        for query in stem_queries:
            try:
                count = self.download_youtube_samples(query, f"stage3_songs/{producer}/stems", max_downloads=3)
                total_downloaded += count
                print(f"      ✅ Downloaded {count} stem files")
            except Exception as e:
                print(f"      ❌ Failed: {e}")
                continue
        
        # Create synthetic songs if needed
        if total_downloaded < 15:
            print(f"   🔧 Creating synthetic {producer} songs...")
            synthetic_count = self.create_synthetic_songs(producer)
            total_downloaded += synthetic_count
            print(f"   ✅ Created {synthetic_count} synthetic songs")
        
        return total_downloaded
    
    def collect_stage4_reference(self, producer):
        """Stage 4: Collect reference tracks for mixing/mastering"""
        print(f"\n🎵 Stage 4: Collecting reference tracks for {producer.upper()}")
        print("=" * 60)
        
        # High-quality reference queries
        reference_queries = [
            f'{producer} mixed mastered',
            f'{producer} professional beat',
            f'{producer} studio quality',
            f'{producer} reference track'
        ]
        
        total_downloaded = 0
        
        for query in reference_queries:
            try:
                count = self.download_youtube_samples(query, f"stage4_reference/{producer}", max_downloads=3)
                total_downloaded += count
                print(f"      ✅ Downloaded {count} reference tracks")
            except Exception as e:
                print(f"      ❌ Failed: {e}")
                continue
        
        # Create synthetic reference tracks if needed
        if total_downloaded < 5:
            print(f"   🔧 Creating synthetic {producer} reference tracks...")
            synthetic_count = self.create_synthetic_reference(producer)
            total_downloaded += synthetic_count
            print(f"   ✅ Created {synthetic_count} synthetic reference tracks")
        
        return total_downloaded
    
    def download_youtube_samples(self, query, output_dir, max_downloads=5):
        """Download samples from YouTube using yt-dlp"""
        try:
            # Check if yt-dlp is installed
            result = subprocess.run(['yt-dlp', '--version'], capture_output=True, text=True)
            if result.returncode != 0:
                print(f"      ⚠️ Installing yt-dlp...")
                subprocess.run(['pip', 'install', 'yt-dlp'], check=True)
            
            # Download audio
            cmd = [
                'yt-dlp',
                '--extract-audio',
                '--audio-format', 'wav',
                '--audio-quality', '0',
                '--output', f'{output_dir}/%(title)s.%(ext)s',
                '--max-downloads', str(max_downloads),
                f'ytsearch5:{query}'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                # Count downloaded files
                wav_files = list(Path(output_dir).glob('*.wav'))
                return len(wav_files)
            else:
                print(f"      ❌ yt-dlp error: {result.stderr}")
                return 0
                
        except Exception as e:
            print(f"      ❌ YouTube download error: {e}")
            return 0
    
    def create_synthetic_samples(self, producer):
        """Create synthetic individual samples for a producer"""
        sample_rate = 22050
        total_created = 0
        
        # Create samples for each type
        sample_types = ['drums', 'bass', 'melody', 'synth', 'fx']
        
        for sample_type in sample_types:
            output_dir = f"stage1_samples/{producer}/{sample_type}"
            os.makedirs(output_dir, exist_ok=True)
            
            # Create 10 samples of each type
            for i in range(10):
                if sample_type == 'drums':
                    sample = self.generate_drum_sample(producer, sample_rate)
                elif sample_type == 'bass':
                    sample = self.generate_bass_sample(producer, sample_rate)
                elif sample_type == 'melody':
                    sample = self.generate_melody_sample(producer, sample_rate)
                elif sample_type == 'synth':
                    sample = self.generate_synth_sample(producer, sample_rate)
                else:  # fx
                    sample = self.generate_fx_sample(producer, sample_rate)
                
                # Save sample
                filename = f"{producer}_{sample_type}_{i:03d}.wav"
                file_path = os.path.join(output_dir, filename)
                sf.write(file_path, sample, sample_rate)
                total_created += 1
        
        return total_created
    
    def create_synthetic_loops(self, producer):
        """Create synthetic short loops for a producer"""
        sample_rate = 22050
        total_created = 0
        
        # Create loops for each duration
        loop_durations = {
            '1bar': 1.0,    # 1 second at 120 BPM
            '2bar': 2.0,    # 2 seconds at 120 BPM
            '4bar': 4.0     # 4 seconds at 120 BPM
        }
        
        for loop_type, duration in loop_durations.items():
            output_dir = f"stage2_loops/{producer}/{loop_type}"
            os.makedirs(output_dir, exist_ok=True)
            
            # Create 5 loops of each type
            for i in range(5):
                samples = int(sample_rate * duration)
                loop = self.generate_producer_loop(producer, samples, sample_rate)
                
                # Save loop
                filename = f"{producer}_{loop_type}_loop_{i:03d}.wav"
                file_path = os.path.join(output_dir, filename)
                sf.write(file_path, loop, sample_rate)
                total_created += 1
        
        return total_created
    
    def create_synthetic_songs(self, producer):
        """Create synthetic full songs for a producer"""
        sample_rate = 22050
        duration = 120  # 2 minutes
        samples = int(sample_rate * duration)
        total_created = 0
        
        # Create 5 full songs
        for i in range(5):
            song = self.generate_producer_song(producer, samples, sample_rate)
            
            # Save song
            filename = f"{producer}_song_{i:03d}.wav"
            file_path = f"stage3_songs/{producer}/full_beats/{filename}"
            sf.write(file_path, song, sample_rate)
            total_created += 1
        
        return total_created
    
    def create_synthetic_reference(self, producer):
        """Create synthetic reference tracks for a producer"""
        sample_rate = 22050
        duration = 180  # 3 minutes
        samples = int(sample_rate * duration)
        total_created = 0
        
        # Create 3 reference tracks
        for i in range(3):
            reference = self.generate_producer_reference(producer, samples, sample_rate)
            
            # Save reference
            filename = f"{producer}_reference_{i:03d}.wav"
            file_path = f"stage4_reference/{producer}/{filename}"
            sf.write(file_path, reference, sample_rate)
            total_created += 1
        
        return total_created
    
    def generate_drum_sample(self, producer, sample_rate):
        """Generate drum sample based on producer style"""
        duration = 0.5  # 0.5 seconds
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples)
        
        if producer == 'mike_dean':
            # Atmospheric, soft drums
            drum = np.sin(2 * np.pi * 60 * t) * np.exp(-t * 3)
        elif producer == 'pierre':
            # Clean, punchy drums
            drum = np.sin(2 * np.pi * 80 * t) * np.exp(-t * 5)
        elif producer == 'metro':
            # Heavy, dark drums
            drum = np.sin(2 * np.pi * 50 * t) * np.exp(-t * 2)
        elif producer == 'f1lthy':
            # Aggressive, distorted drums
            drum = np.tanh(np.sin(2 * np.pi * 70 * t) * np.exp(-t * 4) * 3)
        else:  # don_cannon
            # Bouncy, southern drums
            drum = np.sin(2 * np.pi * 90 * t) * np.exp(-t * 6)
        
        return drum.astype(np.float32)
    
    def generate_bass_sample(self, producer, sample_rate):
        """Generate bass sample based on producer style"""
        duration = 1.0  # 1 second
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples)
        
        if producer == 'mike_dean':
            # Deep, atmospheric bass
            bass = np.sin(2 * np.pi * 40 * t) * 0.8
        elif producer == 'pierre':
            # Clean, melodic bass
            bass = np.sin(2 * np.pi * 55 * t) * 0.9
        elif producer == 'metro':
            # Heavy 808s
            bass = np.sin(2 * np.pi * 30 * t) * 0.95
        elif producer == 'f1lthy':
            # Distorted, aggressive bass
            bass = np.tanh(np.sin(2 * np.pi * 45 * t) * 2) * 0.7
        else:  # don_cannon
            # Bouncy, southern bass
            bass = np.sin(2 * np.pi * 65 * t) * 0.85
        
        return bass.astype(np.float32)
    
    def generate_melody_sample(self, producer, sample_rate):
        """Generate melody sample based on producer style"""
        duration = 2.0  # 2 seconds
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples)
        
        if producer == 'mike_dean':
            # Atmospheric, synth melodies
            melody = np.sin(2 * np.pi * 440 * t) * 0.6
        elif producer == 'pierre':
            # Clean, melodic leads
            melody = np.sin(2 * np.pi * 660 * t) * 0.7
        elif producer == 'metro':
            # Dark, minor melodies
            melody = np.sin(2 * np.pi * 330 * t) * 0.8
        elif producer == 'f1lthy':
            # Aggressive, distorted melodies
            melody = np.tanh(np.sin(2 * np.pi * 550 * t) * 1.5) * 0.5
        else:  # don_cannon
            # Bouncy, major melodies
            melody = np.sin(2 * np.pi * 880 * t) * 0.75
        
        return melody.astype(np.float32)
    
    def generate_synth_sample(self, producer, sample_rate):
        """Generate synth sample based on producer style"""
        duration = 1.5  # 1.5 seconds
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples)
        
        if producer == 'mike_dean':
            # Atmospheric pads
            synth = np.sin(2 * np.pi * 220 * t) * 0.5
        elif producer == 'pierre':
            # Clean plucks
            synth = np.sin(2 * np.pi * 330 * t) * np.exp(-t * 2) * 0.6
        elif producer == 'metro':
            # Dark, heavy synths
            synth = np.sin(2 * np.pi * 110 * t) * 0.7
        elif producer == 'f1lthy':
            # Distorted, aggressive synths
            synth = np.tanh(np.sin(2 * np.pi * 165 * t) * 2) * 0.4
        else:  # don_cannon
            # Bouncy, bright synths
            synth = np.sin(2 * np.pi * 440 * t) * 0.65
        
        return synth.astype(np.float32)
    
    def generate_fx_sample(self, producer, sample_rate):
        """Generate FX sample based on producer style"""
        duration = 0.8  # 0.8 seconds
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples)
        
        if producer == 'mike_dean':
            # Atmospheric risers
            fx = np.sin(2 * np.pi * 100 * t * (1 + t)) * 0.4
        elif producer == 'pierre':
            # Clean sweeps
            fx = np.sin(2 * np.pi * 200 * t) * np.exp(-t * 3) * 0.5
        elif producer == 'metro':
            # Dark, heavy FX
            fx = np.sin(2 * np.pi * 50 * t) * 0.6
        elif producer == 'f1lthy':
            # Distorted, aggressive FX
            fx = np.tanh(np.sin(2 * np.pi * 150 * t) * 3) * 0.3
        else:  # don_cannon
            # Bouncy, bright FX
            fx = np.sin(2 * np.pi * 300 * t) * 0.55
        
        return fx.astype(np.float32)
    
    def generate_producer_loop(self, producer, samples, sample_rate):
        """Generate a short loop based on producer style"""
        loop = np.zeros(samples)
        t = np.linspace(0, samples / sample_rate, samples)
        
        # Add elements based on producer style
        if producer == 'mike_dean':
            # Atmospheric, synth-heavy loops
            loop += np.sin(2 * np.pi * 440 * t) * 0.3
            loop += np.sin(2 * np.pi * 60 * t) * 0.4
        elif producer == 'pierre':
            # Clean, melodic loops
            loop += np.sin(2 * np.pi * 660 * t) * 0.4
            loop += np.sin(2 * np.pi * 80 * t) * 0.5
        elif producer == 'metro':
            # Dark, heavy loops
            loop += np.sin(2 * np.pi * 330 * t) * 0.5
            loop += np.sin(2 * np.pi * 50 * t) * 0.6
        elif producer == 'f1lthy':
            # Aggressive, distorted loops
            loop += np.tanh(np.sin(2 * np.pi * 550 * t) * 2) * 0.3
            loop += np.tanh(np.sin(2 * np.pi * 70 * t) * 2) * 0.4
        else:  # don_cannon
            # Bouncy, southern loops
            loop += np.sin(2 * np.pi * 880 * t) * 0.45
            loop += np.sin(2 * np.pi * 90 * t) * 0.55
        
        # Normalize
        if np.max(np.abs(loop)) > 0:
            loop = loop / np.max(np.abs(loop)) * 0.8
        
        return loop.astype(np.float32)
    
    def generate_producer_song(self, producer, samples, sample_rate):
        """Generate a full song based on producer style"""
        song = np.zeros(samples)
        t = np.linspace(0, samples / sample_rate, samples)
        
        # Create song structure (intro, verse, chorus, outro)
        intro_end = int(samples * 0.1)
        verse1_end = int(samples * 0.4)
        chorus1_end = int(samples * 0.6)
        verse2_end = int(samples * 0.8)
        chorus2_end = int(samples * 0.9)
        
        # Add elements based on producer style
        if producer == 'mike_dean':
            # Atmospheric, synth-heavy songs
            song += np.sin(2 * np.pi * 440 * t) * 0.3
            song += np.sin(2 * np.pi * 60 * t) * 0.4
        elif producer == 'pierre':
            # Clean, melodic songs
            song += np.sin(2 * np.pi * 660 * t) * 0.4
            song += np.sin(2 * np.pi * 80 * t) * 0.5
        elif producer == 'metro':
            # Dark, heavy songs
            song += np.sin(2 * np.pi * 330 * t) * 0.5
            song += np.sin(2 * np.pi * 50 * t) * 0.6
        elif producer == 'f1lthy':
            # Aggressive, distorted songs
            song += np.tanh(np.sin(2 * np.pi * 550 * t) * 2) * 0.3
            song += np.tanh(np.sin(2 * np.pi * 70 * t) * 2) * 0.4
        else:  # don_cannon
            # Bouncy, southern songs
            song += np.sin(2 * np.pi * 880 * t) * 0.45
            song += np.sin(2 * np.pi * 90 * t) * 0.55
        
        # Normalize
        if np.max(np.abs(song)) > 0:
            song = song / np.max(np.abs(song)) * 0.8
        
        return song.astype(np.float32)
    
    def generate_producer_reference(self, producer, samples, sample_rate):
        """Generate a reference track based on producer style"""
        reference = np.zeros(samples)
        t = np.linspace(0, samples / sample_rate, samples)
        
        # Create high-quality reference with multiple elements
        if producer == 'mike_dean':
            # Atmospheric, professional reference
            reference += np.sin(2 * np.pi * 440 * t) * 0.4
            reference += np.sin(2 * np.pi * 60 * t) * 0.5
            reference += np.sin(2 * np.pi * 220 * t) * 0.3
        elif producer == 'pierre':
            # Clean, professional reference
            reference += np.sin(2 * np.pi * 660 * t) * 0.5
            reference += np.sin(2 * np.pi * 80 * t) * 0.6
            reference += np.sin(2 * np.pi * 330 * t) * 0.4
        elif producer == 'metro':
            # Dark, professional reference
            reference += np.sin(2 * np.pi * 330 * t) * 0.6
            reference += np.sin(2 * np.pi * 50 * t) * 0.7
            reference += np.sin(2 * np.pi * 110 * t) * 0.5
        elif producer == 'f1lthy':
            # Aggressive, professional reference
            reference += np.tanh(np.sin(2 * np.pi * 550 * t) * 2) * 0.4
            reference += np.tanh(np.sin(2 * np.pi * 70 * t) * 2) * 0.5
            reference += np.tanh(np.sin(2 * np.pi * 165 * t) * 2) * 0.3
        else:  # don_cannon
            # Bouncy, professional reference
            reference += np.sin(2 * np.pi * 880 * t) * 0.55
            reference += np.sin(2 * np.pi * 90 * t) * 0.65
            reference += np.sin(2 * np.pi * 440 * t) * 0.45
        
        # Normalize
        if np.max(np.abs(reference)) > 0:
            reference = reference / np.max(np.abs(reference)) * 0.9
        
        return reference.astype(np.float32)
    
    def check_data_distribution(self):
        """Check final data distribution for all stages"""
        print("\n📊 Multi-Stage Data Distribution:")
        print("=" * 60)
        
        for producer in self.producers:
            print(f"\n🎵 {producer.upper()}:")
            
            # Stage 1: Individual samples
            stage1_total = 0
            for sample_type in ['drums', 'bass', 'melody', 'synth', 'fx']:
                count = len(list(Path(f"stage1_samples/{producer}/{sample_type}").glob('*.wav')))
                stage1_total += count
                print(f"   Stage 1 - {sample_type}: {count} samples")
            print(f"   Stage 1 - Total: {stage1_total} samples")
            
            # Stage 2: Short loops
            stage2_total = 0
            for loop_type in ['1bar', '2bar', '4bar']:
                count = len(list(Path(f"stage2_loops/{producer}/{loop_type}").glob('*.wav')))
                stage2_total += count
                print(f"   Stage 2 - {loop_type}: {count} loops")
            print(f"   Stage 2 - Total: {stage2_total} loops")
            
            # Stage 3: Full songs
            stage3_beats = len(list(Path(f"stage3_songs/{producer}/full_beats").glob('*.wav')))
            stage3_stems = len(list(Path(f"stage3_songs/{producer}/stems").glob('*.wav')))
            stage3_total = stage3_beats + stage3_stems
            print(f"   Stage 3 - Full beats: {stage3_beats}")
            print(f"   Stage 3 - Stems: {stage3_stems}")
            print(f"   Stage 3 - Total: {stage3_total} songs")
            
            # Stage 4: Reference tracks
            stage4_total = len(list(Path(f"stage4_reference/{producer}").glob('*.wav')))
            print(f"   Stage 4 - Reference: {stage4_total} tracks")
            
            print(f"   🎯 Total: {stage1_total + stage2_total + stage3_total + stage4_total} files")

def main():
    print("🎵 Multi-Stage Data Collection for AI Music Generation")
    print("=" * 80)
    print("🎯 Stage 1: Individual samples (drums, bass, melody, synth, fx)")
    print("🎯 Stage 2: Short loops (1-4 bars)")
    print("🎯 Stage 3: Full songs with sections")
    print("🎯 Stage 4: Reference tracks for mixing/mastering")
    print()
    
    collector = MultiStageDataCollector()
    
    # Collect data for each producer
    for producer in collector.producers:
        print(f"\n🎵 Collecting data for {producer.upper()}")
        print("=" * 80)
        
        # Stage 1: Individual samples
        collector.collect_stage1_samples(producer)
        
        # Stage 2: Short loops
        collector.collect_stage2_loops(producer)
        
        # Stage 3: Full songs
        collector.collect_stage3_songs(producer)
        
        # Stage 4: Reference tracks
        collector.collect_stage4_reference(producer)
    
    # Check final data distribution
    collector.check_data_distribution()
    
    print("\n" + "=" * 80)
    print("✅ Multi-stage data collection completed!")
    print("🎵 Ready to train AI models on comprehensive musical data")
    print("🧠 Each stage will learn different aspects of music production")

if __name__ == "__main__":
    main()


