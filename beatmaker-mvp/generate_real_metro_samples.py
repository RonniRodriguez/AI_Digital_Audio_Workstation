#!/usr/bin/env python3
"""
Generate real Metro Boomin-style samples using proper audio synthesis
"""

import os
import numpy as np
import json
from scipy.io import wavfile
from scipy import signal

def generate_metro_808(duration=4, sample_rate=44100):
    """Generate a Metro Boomin-style 808 bass"""
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # Metro's signature deep 808
    fundamental = 55  # Hz - Deep sub bass
    
    # Generate the 808 with harmonics
    bass = np.sin(2 * np.pi * fundamental * t)  # Fundamental
    bass += 0.3 * np.sin(2 * np.pi * fundamental * 2 * t)  # 2nd harmonic
    bass += 0.1 * np.sin(2 * np.pi * fundamental * 3 * t)  # 3rd harmonic
    
    # Add pitch envelope (slight pitch drop)
    pitch_env = np.exp(-t * 0.5)
    pitched_t = t * (1 + pitch_env * 0.1)
    bass = np.sin(2 * np.pi * fundamental * pitched_t)
    
    # Apply envelope (punchy attack, long decay)
    envelope = np.exp(-t * 1.5)  # Decay
    envelope[:100] = np.linspace(0, 1, 100)  # Quick attack
    bass *= envelope
    
    # Add some saturation/distortion for that Metro grit
    bass = np.tanh(bass * 2) * 0.8
    
    return bass

def generate_metro_kick(duration=0.5, sample_rate=44100):
    """Generate a Metro Boomin-style kick drum"""
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # Kick components
    # 1. Sub punch (60Hz)
    sub = np.sin(2 * np.pi * 60 * t)
    sub_env = np.exp(-t * 35)
    sub *= sub_env
    
    # 2. Body thump (150Hz)
    body = np.sin(2 * np.pi * 150 * t)
    body_env = np.exp(-t * 50)
    body *= body_env * 0.5
    
    # 3. Click/attack (noise)
    click = np.random.normal(0, 1, len(t))
    click_env = np.exp(-t * 200)
    click *= click_env * 0.2
    
    kick = sub + body + click
    kick = np.tanh(kick * 1.5)  # Soft clip
    
    return kick

def generate_metro_hihat(duration=0.1, sample_rate=44100, closed=True):
    """Generate Metro-style hi-hats"""
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # High frequency noise
    hihat = np.random.normal(0, 1, len(t))
    
    # Filter to high frequencies
    nyquist = sample_rate / 2
    if closed:
        # Closed hat - shorter, higher
        cutoff = 8000 / nyquist
        envelope = np.exp(-t * 100)
    else:
        # Open hat - longer, wider frequency
        cutoff = 6000 / nyquist
        envelope = np.exp(-t * 20)
    
    b, a = signal.butter(4, cutoff, 'high')
    hihat = signal.filtfilt(b, a, hihat)
    
    hihat *= envelope * 0.3
    return hihat

def generate_metro_snare(duration=0.2, sample_rate=44100):
    """Generate Metro-style snare"""
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # Tone component (200Hz)
    tone = np.sin(2 * np.pi * 200 * t)
    tone_env = np.exp(-t * 30)
    tone *= tone_env
    
    # Snare rattle (noise)
    noise = np.random.normal(0, 1, len(t))
    noise_env = np.exp(-t * 40)
    
    # Bandpass filter the noise
    nyquist = sample_rate / 2
    low = 200 / nyquist
    high = 8000 / nyquist
    b, a = signal.butter(2, [low, high], 'band')
    noise = signal.filtfilt(b, a, noise)
    noise *= noise_env
    
    snare = tone * 0.5 + noise * 0.5
    snare = np.tanh(snare * 2)
    
    return snare

def generate_metro_synth_pad(duration=4, sample_rate=44100):
    """Generate dark atmospheric pad like Metro uses"""
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # Dark minor chord frequencies (A minor)
    frequencies = [220, 261.63, 329.63]  # A, C, E
    
    pad = np.zeros(len(t))
    for freq in frequencies:
        # Add slight detuning for width
        voice1 = np.sin(2 * np.pi * freq * t)
        voice2 = np.sin(2 * np.pi * (freq * 1.01) * t)
        voice3 = np.sin(2 * np.pi * (freq * 0.99) * t)
        
        pad += (voice1 + voice2 * 0.7 + voice3 * 0.7) / len(frequencies)
    
    # Add filter sweep
    lfo = np.sin(2 * np.pi * 0.25 * t) * 0.5 + 0.5  # 0.25 Hz LFO
    
    # Envelope
    envelope = np.ones(len(t))
    envelope[:int(0.5 * sample_rate)] = np.linspace(0, 1, int(0.5 * sample_rate))  # Fade in
    envelope[-int(0.5 * sample_rate):] = np.linspace(1, 0, int(0.5 * sample_rate))  # Fade out
    
    pad *= envelope * 0.3
    
    # Add reverb-like effect (simple delay)
    delay_samples = int(0.1 * sample_rate)
    delayed = np.zeros(len(pad))
    delayed[delay_samples:] = pad[:-delay_samples] * 0.3
    pad += delayed
    
    return pad

def create_metro_drum_pattern(duration=4, sample_rate=44100):
    """Create a full Metro Boomin drum pattern"""
    samples = int(duration * sample_rate)
    pattern = np.zeros(samples)
    
    bpm = 140
    beat_samples = int(60 / bpm * sample_rate)
    
    # Generate individual drums
    kick = generate_metro_kick(sample_rate=sample_rate)
    snare = generate_metro_snare(sample_rate=sample_rate)
    hihat_closed = generate_metro_hihat(closed=True, sample_rate=sample_rate)
    
    # Metro pattern: Kick on 1 and 3, snare on 2 and 4
    for bar in range(int(duration)):
        bar_offset = bar * sample_rate
        
        # Kicks
        for beat in [0, beat_samples * 2]:
            pos = int(bar_offset + beat)
            if pos + len(kick) < len(pattern):
                pattern[pos:pos + len(kick)] += kick
        
        # Snares
        for beat in [beat_samples, beat_samples * 3]:
            pos = int(bar_offset + beat)
            if pos + len(snare) < len(pattern):
                pattern[pos:pos + len(snare)] += snare * 0.8
        
        # Hi-hats (trap pattern)
        hihat_pattern = [0, 0.25, 0.5, 0.625, 0.75, 0.875, 1, 1.25, 1.5, 1.75, 2, 2.125, 2.25, 2.5, 2.75, 3, 3.25, 3.5, 3.75]
        for beat in hihat_pattern:
            pos = int(bar_offset + beat * beat_samples / 4)
            if pos + len(hihat_closed) < len(pattern):
                pattern[pos:pos + len(hihat_closed)] += hihat_closed * 0.6
    
    # Normalize
    pattern = pattern / np.max(np.abs(pattern)) * 0.8
    
    return pattern

def save_wav(filename, audio, sample_rate=44100):
    """Save audio as WAV file"""
    # Ensure audio is in the right range
    audio = np.clip(audio, -1, 1)
    
    # Convert to 16-bit PCM
    audio_16bit = (audio * 32767).astype(np.int16)
    
    # Use scipy.io.wavfile.write with proper parameters
    wavfile.write(filename, sample_rate, audio_16bit)
    
    print(f"💾 Saved {filename}: {len(audio)} samples at {sample_rate}Hz")

def main():
    """Generate Metro Boomin style samples"""
    output_dir = "beatmaker-mvp/public/ai_generated_samples"
    os.makedirs(output_dir, exist_ok=True)
    
    print("🎵 Generating real Metro Boomin-style samples...")
    
    # Generate drum pattern
    print("🥁 Creating Metro drum pattern...")
    drums = create_metro_drum_pattern(duration=4)
    save_wav(os.path.join(output_dir, "metro_drums_real.wav"), drums)
    
    # Generate 808 bass
    print("🎸 Creating Metro 808...")
    bass = generate_metro_808(duration=4)
    save_wav(os.path.join(output_dir, "metro_808_real.wav"), bass)
    
    # Generate atmospheric pad
    print("🎹 Creating dark atmospheric pad...")
    pad = generate_metro_synth_pad(duration=4)
    save_wav(os.path.join(output_dir, "metro_pad_real.wav"), pad)
    
    # Create a full Metro-style beat
    print("🎼 Mixing full Metro beat...")
    full_beat = np.zeros(len(drums))
    
    # Mix stems
    full_beat += drums * 0.8  # Drums prominent
    full_beat += bass * 0.6   # Heavy 808
    full_beat += pad * 0.3    # Atmospheric background
    
    # Master compression/limiting
    full_beat = np.tanh(full_beat * 0.7)
    full_beat = full_beat / np.max(np.abs(full_beat)) * 0.9
    
    save_wav(os.path.join(output_dir, "metro_full_beat_real.wav"), full_beat)
    
    # Update samples JSON
    metro_samples = [
        {
            "filename": "metro_drums_real.wav",
            "producer": "metro",
            "stemType": "drums",
            "duration": 4,
            "bpm": 140,
            "key": "A minor"
        },
        {
            "filename": "metro_808_real.wav",
            "producer": "metro",
            "stemType": "bass",
            "duration": 4,
            "bpm": 140,
            "key": "A minor"
        },
        {
            "filename": "metro_pad_real.wav",
            "producer": "metro",
            "stemType": "synths",
            "duration": 4,
            "bpm": 140,
            "key": "A minor"
        },
        {
            "filename": "metro_full_beat_real.wav",
            "producer": "metro",
            "stemType": "full",
            "duration": 4,
            "bpm": 140,
            "key": "A minor"
        }
    ]
    
    with open(os.path.join(output_dir, "metro_samples.json"), 'w') as f:
        json.dump(metro_samples, f, indent=2)
    
    print("✅ Metro Boomin samples generated successfully!")
    print(f"📁 Files saved to: {output_dir}")
    
    # List generated files and verify they're valid
    for sample in metro_samples:
        file_path = os.path.join(output_dir, sample['filename'])
        if os.path.exists(file_path):
            size = os.path.getsize(file_path) / 1024
            
            # Test if the WAV file is valid
            try:
                test_rate, test_data = wavfile.read(file_path)
                print(f"  ✓ {sample['filename']} ({size:.1f} KB) - Valid WAV: {test_rate}Hz, {len(test_data)} samples")
            except Exception as e:
                print(f"  ❌ {sample['filename']} ({size:.1f} KB) - Invalid WAV: {e}")

if __name__ == "__main__":
    main()
