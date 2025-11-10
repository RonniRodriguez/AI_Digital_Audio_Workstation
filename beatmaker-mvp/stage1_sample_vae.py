#!/usr/bin/env python3
"""
Stage 1: Sample Understanding (Low-Level Sound Modeling)
VAE model for learning individual instrument/sample characteristics
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import librosa
import soundfile as sf
from pathlib import Path
import json
from tqdm import tqdm

class SampleVAE(nn.Module):
    """Variational Autoencoder for audio sample generation"""
    
    def __init__(self, input_dim=44100, latent_dim=128, hidden_dims=[512, 256]):
        super(SampleVAE, self).__init__()
        
        self.input_dim = input_dim
        self.latent_dim = latent_dim
        
        # Encoder
        encoder_layers = []
        prev_dim = input_dim
        
        for hidden_dim in hidden_dims:
            encoder_layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.ReLU(),
                nn.Dropout(0.2)
            ])
            prev_dim = hidden_dim
        
        self.encoder = nn.Sequential(*encoder_layers)
        
        # Latent space
        self.fc_mu = nn.Linear(prev_dim, latent_dim)
        self.fc_logvar = nn.Linear(prev_dim, latent_dim)
        
        # Decoder
        decoder_layers = []
        prev_dim = latent_dim
        
        for hidden_dim in reversed(hidden_dims):
            decoder_layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.ReLU(),
                nn.Dropout(0.2)
            ])
            prev_dim = hidden_dim
        
        decoder_layers.append(nn.Linear(prev_dim, input_dim))
        decoder_layers.append(nn.Tanh())  # Output between -1 and 1
        
        self.decoder = nn.Sequential(*decoder_layers)
    
    def encode(self, x):
        """Encode input to latent space"""
        h = self.encoder(x)
        mu = self.fc_mu(h)
        logvar = self.fc_logvar(h)
        return mu, logvar
    
    def reparameterize(self, mu, logvar):
        """Reparameterization trick"""
        std = torch.exp(0.5 * logvar)
        eps = torch.randn_like(std)
        return mu + eps * std
    
    def decode(self, z):
        """Decode latent vector to audio"""
        return self.decoder(z)
    
    def forward(self, x):
        """Forward pass"""
        mu, logvar = self.encode(x)
        z = self.reparameterize(mu, logvar)
        recon = self.decode(z)
        return recon, mu, logvar

class SampleDataset(Dataset):
    """Dataset for individual audio samples"""
    
    def __init__(self, data_dir, sample_rate=22050, max_duration=2.0):
        self.data_dir = Path(data_dir)
        self.sample_rate = sample_rate
        self.max_samples = int(sample_rate * max_duration)
        self.samples = []
        self.labels = []
        
        self.load_samples()
    
    def load_samples(self):
        """Load all audio samples from directory structure"""
        print("🎵 Loading audio samples...")
        
        for producer_dir in self.data_dir.iterdir():
            if not producer_dir.is_dir():
                continue
                
            producer = producer_dir.name
            print(f"   📁 Loading {producer} samples...")
            
            for sample_type_dir in producer_dir.iterdir():
                if not sample_type_dir.is_dir():
                    continue
                    
                sample_type = sample_type_dir.name
                
                for wav_file in sample_type_dir.glob("*.wav"):
                    try:
                        # Load audio
                        audio, sr = librosa.load(wav_file, sr=self.sample_rate, duration=2.0)
                        
                        # Ensure consistent length
                        if len(audio) > self.max_samples:
                            audio = audio[:self.max_samples]
                        elif len(audio) < self.max_samples:
                            audio = np.pad(audio, (0, self.max_samples - len(audio)), mode='constant')
                        
                        # Normalize
                        if np.max(np.abs(audio)) > 0:
                            audio = audio / np.max(np.abs(audio))
                        
                        self.samples.append(audio)
                        self.labels.append({
                            'producer': producer,
                            'sample_type': sample_type,
                            'filename': wav_file.name
                        })
                        
                    except Exception as e:
                        print(f"   ⚠️ Error loading {wav_file}: {e}")
                        continue
        
        print(f"   ✅ Loaded {len(self.samples)} samples")
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        sample = torch.FloatTensor(self.samples[idx])
        label = self.labels[idx]
        return sample, label

def vae_loss(recon_x, x, mu, logvar, beta=1.0):
    """VAE loss function"""
    # Reconstruction loss
    recon_loss = nn.MSELoss()(recon_x, x)
    
    # KL divergence loss
    kl_loss = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
    kl_loss = kl_loss / x.size(0)  # Normalize by batch size
    
    return recon_loss + beta * kl_loss, recon_loss, kl_loss

def train_stage1_vae():
    """Train Stage 1 VAE model"""
    print("🎵 Stage 1: Training Sample VAE")
    print("=" * 60)
    
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"🔧 Using device: {device}")
    
    # Create dataset
    dataset = SampleDataset('stage1_samples')
    dataloader = DataLoader(dataset, batch_size=32, shuffle=True, num_workers=0)
    
    print(f"📊 Dataset size: {len(dataset)} samples")
    
    # Create model
    model = SampleVAE(input_dim=44100, latent_dim=128, hidden_dims=[512, 256]).to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    print(f"🧠 Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Training loop
    model.train()
    num_epochs = 50
    
    for epoch in range(num_epochs):
        total_loss = 0
        total_recon_loss = 0
        total_kl_loss = 0
        
        pbar = tqdm(dataloader, desc=f"Epoch {epoch+1}/{num_epochs}")
        
        for batch_idx, (samples, labels) in enumerate(pbar):
            samples = samples.to(device)
            
            optimizer.zero_grad()
            
            # Forward pass
            recon_samples, mu, logvar = model(samples)
            
            # Calculate loss
            loss, recon_loss, kl_loss = vae_loss(recon_samples, samples, mu, logvar, beta=0.5)
            
            # Backward pass
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            total_recon_loss += recon_loss.item()
            total_kl_loss += kl_loss.item()
            
            # Update progress bar
            pbar.set_postfix({
                'Loss': f'{loss.item():.4f}',
                'Recon': f'{recon_loss.item():.4f}',
                'KL': f'{kl_loss.item():.4f}'
            })
        
        # Print epoch summary
        avg_loss = total_loss / len(dataloader)
        avg_recon = total_recon_loss / len(dataloader)
        avg_kl = total_kl_loss / len(dataloader)
        
        print(f"Epoch {epoch+1}: Loss={avg_loss:.4f}, Recon={avg_recon:.4f}, KL={avg_kl:.4f}")
        
        # Save checkpoint every 10 epochs
        if (epoch + 1) % 10 == 0:
            checkpoint_path = f'stage1_vae_checkpoint_epoch_{epoch+1}.pth'
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'loss': avg_loss,
            }, checkpoint_path)
            print(f"💾 Saved checkpoint: {checkpoint_path}")
    
    # Save final model
    final_model_path = 'stage1_vae_final.pth'
    torch.save({
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'input_dim': 44100,
        'latent_dim': 128,
        'hidden_dims': [512, 256]
    }, final_model_path)
    
    print(f"✅ Stage 1 VAE training completed!")
    print(f"💾 Final model saved: {final_model_path}")
    
    return model

def generate_samples(model, producer, sample_type, num_samples=5, device='cpu'):
    """Generate new samples using trained VAE"""
    model.eval()
    
    with torch.no_grad():
        # Generate random latent vectors
        z = torch.randn(num_samples, model.latent_dim).to(device)
        
        # Decode to audio
        generated_samples = model.decode(z)
        
        # Convert to numpy and save
        os.makedirs(f'generated_samples/{producer}/{sample_type}', exist_ok=True)
        
        for i, sample in enumerate(generated_samples):
            audio = sample.cpu().numpy()
            
            # Normalize
            if np.max(np.abs(audio)) > 0:
                audio = audio / np.max(np.abs(audio))
            
            # Save as WAV
            filename = f'generated_samples/{producer}/{sample_type}/generated_{i:03d}.wav'
            sf.write(filename, audio, 22050)
            print(f"🎵 Generated: {filename}")

def test_stage1_vae():
    """Test the trained VAE model"""
    print("\n🧪 Testing Stage 1 VAE")
    print("=" * 60)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # Load model
    checkpoint = torch.load('stage1_vae_final.pth', map_location=device)
    model = SampleVAE(
        input_dim=checkpoint['input_dim'],
        latent_dim=checkpoint['latent_dim'],
        hidden_dims=checkpoint['hidden_dims']
    ).to(device)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    
    print("✅ Model loaded successfully")
    
    # Generate samples for each producer and type
    producers = ['mike_dean', 'pierre', 'metro', 'f1lthy', 'don_cannon']
    sample_types = ['drums', 'bass', 'melody', 'synth', 'fx']
    
    for producer in producers:
        print(f"\n🎵 Generating samples for {producer.upper()}")
        for sample_type in sample_types:
            print(f"   🎵 Generating {sample_type} samples...")
            generate_samples(model, producer, sample_type, num_samples=3, device=device)
    
    print("\n✅ Sample generation completed!")

def main():
    print("🎵 Stage 1: Sample Understanding VAE")
    print("=" * 80)
    print("🎯 Goal: Learn individual instrument/sample characteristics")
    print("🧠 Model: Variational Autoencoder")
    print("📊 Input: Individual audio samples (drums, bass, melody, synth, fx)")
    print("📊 Output: Latent representations + generated samples")
    print()
    
    # Train the VAE
    model = train_stage1_vae()
    
    # Test the VAE
    test_stage1_vae()
    
    print("\n" + "=" * 80)
    print("✅ Stage 1 completed!")
    print("🎵 VAE learned individual sample characteristics")
    print("🧠 Ready for Stage 2: Pattern & Sequence Learning")

if __name__ == "__main__":
    main()
