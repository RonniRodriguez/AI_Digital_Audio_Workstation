#!/usr/bin/env python3
"""
Generate beats using the trained Smart AI
"""

import os
import numpy as np
import torch
import torch.nn as nn
import librosa
import soundfile as sf
import json
import shutil

device = torch.device("cpu")

class ProducerStyleNetwork(nn.Module):
    """Simple network to learn producer arrangement patterns"""
    
    def __init__(self, n_producers=10, n_instruments=6):
        super().__init__()
        
        # Producer embedding
        self.producer_embedding = nn.Embedding(n_producers, 64)
        
        # Pattern generator - learns when to play each instrument
        self.pattern_net = nn.Sequential(
            nn.Linear(64, 128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, 256),
            nn.ReLU(),
            nn.Linear(256, n_instruments * 16),  # 16 steps, 6 instruments
            nn.Sigmoid()  # Probability of playing
        )
        
        # Arrangement rules
        self.arrangement_net = nn.Sequential(
            nn.Linear(64, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, 4)  # Intro, Verse, Chorus, Outro probabilities
        )
    
    def forward(self, producer_id):
        # Get producer style
        style = self.producer_embedding(producer_id)
        
        # Generate pattern
        pattern = self.pattern_net(style)
        pattern = pattern.view(-1, 6, 16)  # [batch, instruments, steps]
        
        # Get arrangement
        arrangement = self.arrangement_net(style)
        arrangement = torch.softmax(arrangement, dim=1)
        
        return pattern, arrangement

def generate_beat_with_ai(producer="metro", duration=30):
    """Generate a beat using the trained AI and real samples"""
    print(f"\n🎵 Generating {producer.upper()} beat with AI...")
    
    # Load model
    checkpoint = torch.load('simple_smart_ai.pth', map_location=device, weights_only=False)
    producer_map = checkpoint['producer_map']
    
    model = ProducerStyleNetwork(n_producers=len(producer_map))
    model.load_state_dict(checkpoint['model'])
    model.eval()
    
    # Get producer ID
    producer_id = producer_map.get(producer, 0)
    
    # Generate pattern
    with torch.no_grad():
        pattern, arrangement = model(torch.LongTensor([producer_id]))
    
    pattern = pattern.squeeze().numpy()
    arrangement = arrangement.squeeze().numpy()
    
    print(f"📊 AI-Generated Pattern for {producer}:")
    instruments = ['Kick', 'Snare', 'HiHat', '808', 'Synth', 'FX']
    for i, inst in enumerate(instruments):
        pattern_str = ''.join(['■' if p > 0.5 else '□' for p in pattern[i]])
        print(f"  {inst:6s}: {pattern_str}")
    
    # Load real samples
    sample_dir = f"real_producer_dataset/{producer}"
    samples = {}
    
    # Map categories to instruments
    category_map = {
        'drums': ['kick', 'snare', 'hihat'],
        '808s': ['808'],
        'synths': ['synth'],
        'fx': ['fx']
    }
    
    print(f"\n📂 Loading real samples from {sample_dir}...")
    
    for category, inst_types in category_map.items():
        cat_dir = os.path.join(sample_dir, category)
        if os.path.exists(cat_dir):
            files = [f for f in os.listdir(cat_dir) if f.endswith('.wav')]
            if files:
                # Load first sample of each type
                for inst_type in inst_types:
                    for f in files:
                        if inst_type in f.lower() or category == inst_type + 's':
                            try:
                                audio, sr = librosa.load(os.path.join(cat_dir, f), sr=22050)
                                samples[inst_type] = audio[:22050]  # 1 second max
                                print(f"  ✅ Loaded {inst_type}: {f}")
                                break
                            except:
                                pass
    
    # Create beat
    print(f"\n🎼 Arranging beat with AI pattern...")
    sr = 22050
    beat_length = int(sr * duration)
    beat = np.zeros(beat_length)
    
    # BPM and timing
    bpm = 140 if producer == "metro" else 160
    samples_per_beat = int(60 * sr / bpm)
    samples_per_16th = samples_per_beat // 4
    
    # Apply pattern
    for bar in range(duration * bpm // (60 * 4)):  # Number of bars
        bar_offset = bar * 16 * samples_per_16th
        
        for step in range(16):
            step_offset = bar_offset + step * samples_per_16th
            
            # Add each instrument based on AI pattern
            if 'kick' in samples and pattern[0][step] > 0.5:
                end = min(step_offset + len(samples['kick']), beat_length)
                beat[step_offset:end] += samples['kick'][:end-step_offset] * 0.8
            
            if 'snare' in samples and pattern[1][step] > 0.5:
                end = min(step_offset + len(samples['snare']), beat_length)
                beat[step_offset:end] += samples['snare'][:end-step_offset] * 0.7
            
            if 'hihat' in samples and pattern[2][step] > 0.5:
                end = min(step_offset + len(samples['hihat']), beat_length)
                beat[step_offset:end] += samples['hihat'][:end-step_offset] * 0.3
            
            if '808' in samples and pattern[3][step] > 0.5:
                end = min(step_offset + len(samples['808']), beat_length)
                beat[step_offset:end] += samples['808'][:end-step_offset] * 0.9
            
            if 'synth' in samples and pattern[4][step] > 0.5:
                end = min(step_offset + len(samples['synth']), beat_length)
                beat[step_offset:end] += samples['synth'][:end-step_offset] * 0.5
    
    # Normalize
    beat = beat / (np.max(np.abs(beat)) + 1e-8)
    beat *= 0.9  # Leave headroom
    
    # Save
    output_dir = "ai_generated_beats"
    os.makedirs(output_dir, exist_ok=True)
    output_file = f"{output_dir}/{producer}_smart_ai_beat.wav"
    
    sf.write(output_file, beat, sr)
    print(f"\n✅ Saved beat to: {output_file}")
    
    # Also save for frontend
    public_dir = "public/ai_generated_samples"
    os.makedirs(public_dir, exist_ok=True)
    
    beat_info = {
        "producer": producer,
        "bpm": bpm,
        "duration": duration,
        "pattern": pattern.tolist(),
        "arrangement": arrangement.tolist(),
        "audio_file": f"{producer}_smart_ai_beat.wav",
        "ai_generated": True,
        "model": "Smart Sample Synthesizer",
        "description": f"AI-arranged {producer.upper()} beat using real samples"
    }
    
    # Save JSON
    with open(f"{public_dir}/{producer}_smart_ai.json", "w") as f:
        json.dump(beat_info, f, indent=2)
    
    # Copy WAV to public
    shutil.copy(output_file, f"{public_dir}/{producer}_smart_ai_beat.wav")
    
    print(f"✅ Saved to frontend: {public_dir}/{producer}_smart_ai.json")
    
    return output_file

def main():
    print("🚀 AI Beat Generator")
    print("=" * 60)
    print("📋 Using trained AI to generate beats")
    
    # Generate for all producers
    producers = ["metro", "pierre", "kanye", "tm88", "wheezy"]
    
    for producer in producers:
        try:
            generate_beat_with_ai(producer, duration=30)
        except Exception as e:
            print(f"⚠️ Error generating {producer}: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 AI Beat Generation Complete!")
    print("📁 Generated beats in: ai_generated_beats/")
    print("🎵 Ready for playback in the app!")

if __name__ == "__main__":
    main()


