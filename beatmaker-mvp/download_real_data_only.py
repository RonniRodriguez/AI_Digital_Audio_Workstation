#!/usr/bin/env python3
"""
Download ONLY real data - no synthetic fallbacks
Fails if real data cannot be downloaded
"""

import os
import subprocess
import time
from pathlib import Path

class RealDataDownloader:
    """Downloads only real data, fails if downloads don't work"""
    
    def __init__(self):
        self.producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
        self.setup_directories()
    
    def setup_directories(self):
        """Create directory structure"""
        print("📁 Setting up directory structure...")
        
        for producer in self.producers:
            # Stage 1: Individual samples
            os.makedirs(f"stage1_samples/{producer}/drums", exist_ok=True)
            os.makedirs(f"stage1_samples/{producer}/bass", exist_ok=True)
            os.makedirs(f"stage1_samples/{producer}/melody", exist_ok=True)
            os.makedirs(f"stage1_samples/{producer}/synth", exist_ok=True)
            os.makedirs(f"stage1_samples/{producer}/fx", exist_ok=True)
            
            # Stage 2: Short loops
            os.makedirs(f"stage2_loops/{producer}/1bar", exist_ok=True)
            os.makedirs(f"stage2_loops/{producer}/2bar", exist_ok=True)
            os.makedirs(f"stage2_loops/{producer}/4bar", exist_ok=True)
            
            # Stage 3: Full songs
            os.makedirs(f"stage3_songs/{producer}/full_beats", exist_ok=True)
            os.makedirs(f"stage3_songs/{producer}/stems", exist_ok=True)
            
            # Stage 4: Reference tracks
            os.makedirs(f"stage4_reference/{producer}", exist_ok=True)
        
        print("✅ Directory structure created")
    
    def download_real_samples(self, producer):
        """Download real samples for a producer - NO SYNTHETIC FALLBACKS"""
        print(f"\n🎵 Downloading REAL samples for {producer.upper()}")
        print("=" * 60)
        
        # Define sample types and their search queries
        sample_types = {
            'drums': [
                f'{producer} kick drum sample',
                f'{producer} snare sample',
                f'{producer} hi hat sample',
                f'{producer} percussion sample'
            ],
            'bass': [
                f'{producer} bass sample',
                f'{producer} 808 sample',
                f'{producer} sub bass sample'
            ],
            'melody': [
                f'{producer} melody sample',
                f'{producer} lead sample',
                f'{producer} piano sample'
            ],
            'synth': [
                f'{producer} synth sample',
                f'{producer} pad sample',
                f'{producer} arp sample'
            ],
            'fx': [
                f'{producer} fx sample',
                f'{producer} effect sample',
                f'{producer} riser sample'
            ]
        }
        
        total_downloaded = 0
        category_counts = {}
        
        for sample_type, queries in sample_types.items():
            print(f"   🎵 Downloading {sample_type} samples...")
            output_dir = f"stage1_samples/{producer}/{sample_type}"
            category_downloaded = 0
            
            for query in queries:
                try:
                    count = self.download_youtube_audio(query, output_dir, max_downloads=3)
                    category_downloaded += count
                    print(f"      ✅ Downloaded {count} {sample_type} samples")
                except Exception as e:
                    print(f"      ❌ Failed: {e}")
                    continue
            
            category_counts[sample_type] = category_downloaded
            total_downloaded += category_downloaded
            print(f"   📊 {sample_type}: {category_downloaded} files downloaded")
            
            # Check if this category failed completely
            if category_downloaded == 0:
                raise Exception(f"❌ FAILED to download ANY {sample_type} samples for {producer}. Category download failed!")
        
        if total_downloaded < 20:
            raise Exception(f"❌ Only downloaded {total_downloaded} samples for {producer}. Need at least 20. Download failed!")
        
        print(f"   ✅ Successfully downloaded {total_downloaded} real samples for {producer}")
        print(f"   📊 Category breakdown: {category_counts}")
        return total_downloaded
    
    def download_real_loops(self, producer):
        """Download real loops for a producer - NO SYNTHETIC FALLBACKS"""
        print(f"\n🎵 Downloading REAL loops for {producer.upper()}")
        print("=" * 60)
        
        # Define loop types and durations
        loop_types = {
            '1bar': ['1 bar', '4 beats', 'short loop'],
            '2bar': ['2 bar', '8 beats', 'medium loop'],
            '4bar': ['4 bar', '16 beats', 'long loop']
        }
        
        total_downloaded = 0
        category_counts = {}
        
        for loop_type, keywords in loop_types.items():
            print(f"   🎵 Downloading {loop_type} loops...")
            output_dir = f"stage2_loops/{producer}/{loop_type}"
            category_downloaded = 0
            
            for keyword in keywords:
                query = f"{producer} {keyword} beat loop"
                try:
                    count = self.download_youtube_audio(query, output_dir, max_downloads=2)
                    category_downloaded += count
                    print(f"      ✅ Downloaded {count} {loop_type} loops")
                except Exception as e:
                    print(f"      ❌ Failed: {e}")
                    continue
            
            category_counts[loop_type] = category_downloaded
            total_downloaded += category_downloaded
            print(f"   📊 {loop_type}: {category_downloaded} files downloaded")
            
            # Check if this category failed completely
            if category_downloaded == 0:
                raise Exception(f"❌ FAILED to download ANY {loop_type} loops for {producer}. Category download failed!")
        
        if total_downloaded < 10:
            raise Exception(f"❌ Only downloaded {total_downloaded} loops for {producer}. Need at least 10. Download failed!")
        
        print(f"   ✅ Successfully downloaded {total_downloaded} real loops for {producer}")
        print(f"   📊 Category breakdown: {category_counts}")
        return total_downloaded
    
    def download_real_songs(self, producer):
        """Download real songs for a producer - NO SYNTHETIC FALLBACKS"""
        print(f"\n🎵 Downloading REAL songs for {producer.upper()}")
        print("=" * 60)
        
        # Full beat queries
        full_beat_queries = [
            f'{producer} type beat',
            f'{producer} instrumental',
            f'{producer} producer beat',
            f'{producer} full beat'
        ]
        
        total_downloaded = 0
        category_counts = {}
        
        # Download full beats
        print("   🎵 Downloading full beats...")
        full_beats_downloaded = 0
        for query in full_beat_queries:
            try:
                count = self.download_youtube_audio(query, f"stage3_songs/{producer}/full_beats", max_downloads=3)
                full_beats_downloaded += count
                print(f"      ✅ Downloaded {count} full beats")
            except Exception as e:
                print(f"      ❌ Failed: {e}")
                continue
        
        category_counts['full_beats'] = full_beats_downloaded
        total_downloaded += full_beats_downloaded
        print(f"   📊 full_beats: {full_beats_downloaded} files downloaded")
        
        # Check if full beats failed completely
        if full_beats_downloaded == 0:
            raise Exception(f"❌ FAILED to download ANY full beats for {producer}. Category download failed!")
        
        # Download stems if available
        print("   🎵 Downloading stems...")
        stem_queries = [
            f'{producer} stems',
            f'{producer} multitrack'
        ]
        
        stems_downloaded = 0
        for query in stem_queries:
            try:
                count = self.download_youtube_audio(query, f"stage3_songs/{producer}/stems", max_downloads=2)
                stems_downloaded += count
                print(f"      ✅ Downloaded {count} stem files")
            except Exception as e:
                print(f"      ❌ Failed: {e}")
                continue
        
        category_counts['stems'] = stems_downloaded
        total_downloaded += stems_downloaded
        print(f"   📊 stems: {stems_downloaded} files downloaded")
        
        # Note: Stems are optional, so we don't fail if 0 stems downloaded
        
        if total_downloaded < 8:
            raise Exception(f"❌ Only downloaded {total_downloaded} songs for {producer}. Need at least 8. Download failed!")
        
        print(f"   ✅ Successfully downloaded {total_downloaded} real songs for {producer}")
        print(f"   📊 Category breakdown: {category_counts}")
        return total_downloaded
    
    def download_real_reference(self, producer):
        """Download real reference tracks for a producer - NO SYNTHETIC FALLBACKS"""
        print(f"\n🎵 Downloading REAL reference tracks for {producer.upper()}")
        print("=" * 60)
        
        # High-quality reference queries
        reference_queries = [
            f'{producer} mixed mastered',
            f'{producer} professional beat',
            f'{producer} studio quality'
        ]
        
        total_downloaded = 0
        category_counts = {}
        
        for query in reference_queries:
            try:
                count = self.download_youtube_audio(query, f"stage4_reference/{producer}", max_downloads=2)
                total_downloaded += count
                print(f"      ✅ Downloaded {count} reference tracks")
            except Exception as e:
                print(f"      ❌ Failed: {e}")
                continue
        
        category_counts['reference'] = total_downloaded
        print(f"   📊 reference: {total_downloaded} files downloaded")
        
        # Check if reference tracks failed completely
        if total_downloaded == 0:
            raise Exception(f"❌ FAILED to download ANY reference tracks for {producer}. Category download failed!")
        
        if total_downloaded < 3:
            raise Exception(f"❌ Only downloaded {total_downloaded} reference tracks for {producer}. Need at least 3. Download failed!")
        
        print(f"   ✅ Successfully downloaded {total_downloaded} real reference tracks for {producer}")
        print(f"   📊 Category breakdown: {category_counts}")
        return total_downloaded
    
    def download_youtube_audio(self, query, output_dir, max_downloads=5):
        """Download audio from YouTube using yt-dlp"""
        try:
            # Check if yt-dlp is installed
            result = subprocess.run(['yt-dlp', '--version'], capture_output=True, text=True)
            if result.returncode != 0:
                raise Exception("yt-dlp not installed!")
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Download audio with proper escaping
            cmd = [
                'yt-dlp',
                '--extract-audio',
                '--audio-format', 'wav',
                '--audio-quality', '0',
                '--output', f'{output_dir}/%(title)s.%(ext)s',
                '--max-downloads', str(max_downloads),
                f'ytsearch5:{query}'
            ]
            
            print(f"      🔍 Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            # Count downloaded files regardless of exit code
            # yt-dlp returns 0 even when hitting max-downloads limit
            wav_files = list(Path(output_dir).glob('*.wav'))
            print(f"      📁 Found {len(wav_files)} WAV files in {output_dir}")
            
            if len(wav_files) > 0:
                return len(wav_files)
            elif result.returncode == 0:
                # No files found but yt-dlp succeeded - might be empty search results
                print(f"      ⚠️ No files downloaded but yt-dlp succeeded")
                return 0
            else:
                print(f"      ❌ yt-dlp stderr: {result.stderr}")
                print(f"      ❌ yt-dlp stdout: {result.stdout}")
                raise Exception(f"yt-dlp error: {result.stderr}")
                
        except Exception as e:
            print(f"      ❌ Exception: {e}")
            raise Exception(f"YouTube download error: {e}")
    
    def check_final_data(self):
        """Check final data distribution"""
        print("\n📊 Final Real Data Distribution:")
        print("=" * 60)
        
        total_files = 0
        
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
            
            producer_total = stage1_total + stage2_total + stage3_total + stage4_total
            total_files += producer_total
            print(f"   🎯 Total: {producer_total} files")
        
        print(f"\n🎯 GRAND TOTAL: {total_files} REAL files downloaded")
        return total_files

def main():
    print("🎵 REAL DATA DOWNLOADER - NO SYNTHETIC FALLBACKS")
    print("=" * 80)
    print("🎯 This script will ONLY download real data")
    print("❌ If real data cannot be downloaded, the script will FAIL")
    print("✅ No synthetic data will be created")
    print()
    
    downloader = RealDataDownloader()
    
    # Download data for each producer
    for producer in downloader.producers:
        print(f"\n🎵 Downloading REAL data for {producer.upper()}")
        print("=" * 80)
        
        try:
            # Stage 1: Individual samples
            downloader.download_real_samples(producer)
            
            # Stage 2: Short loops
            downloader.download_real_loops(producer)
            
            # Stage 3: Full songs
            downloader.download_real_songs(producer)
            
            # Stage 4: Reference tracks
            downloader.download_real_reference(producer)
            
            print(f"✅ Successfully downloaded REAL data for {producer.upper()}")
            
        except Exception as e:
            print(f"❌ FAILED to download real data for {producer.upper()}: {e}")
            print("🛑 Stopping - no synthetic data will be created")
            return
    
    # Check final data distribution
    total_files = downloader.check_final_data()
    
    print("\n" + "=" * 80)
    print("✅ REAL DATA DOWNLOAD COMPLETED!")
    print(f"🎵 Downloaded {total_files} REAL files total")
    print("🧠 Ready to train AI models on REAL musical data")
    print("❌ No synthetic data was created")

if __name__ == "__main__":
    main()
