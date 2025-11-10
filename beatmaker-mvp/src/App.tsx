import React, { useState, useEffect } from 'react';
import { SimpleAIGeneration } from './components/SimpleAIGeneration';
import { DataCollection } from './components/DataCollection';
import './styles.css';

// === AI-FIRST MUSIC CREATION APP ===
// This is now a pure AI producer studio - no manual DAW complexity!

interface AIGeneratedTrack {
  id: string;
  name: string;
  prompt: string;
  audioBuffer: AudioBuffer;
  duration: number;
  timestamp: Date;
  rating?: number;
  feedback?: string;
}

function App() {
  const [generatedTracks, setGeneratedTracks] = useState<AIGeneratedTrack[]>([]);
  const [currentTrack, setCurrentTrack] = useState<AIGeneratedTrack | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [audioContext, setAudioContext] = useState<AudioContext | null>(null);
  const [currentAudioSource, setCurrentAudioSource] = useState<AudioBufferSourceNode | null>(null);
  const [activeTab, setActiveTab] = useState<'generate' | 'library' | 'styles' | 'data'>('data');

  useEffect(() => {
    // Initialize audio context
    const initAudio = async () => {
      const context = new AudioContext();
      setAudioContext(context);
    };
    initAudio();

    // Load saved tracks from localStorage
    const savedTracks = localStorage.getItem('aiGeneratedTracks');
    if (savedTracks) {
      setGeneratedTracks(JSON.parse(savedTracks));
    }
  }, []);

  // Save tracks to localStorage whenever they change
  useEffect(() => {
    localStorage.setItem('aiGeneratedTracks', JSON.stringify(generatedTracks));
  }, [generatedTracks]);

  const handleGeneratedTrack = (track: AIGeneratedTrack) => {
    const newTrack: AIGeneratedTrack = {
      ...track,
      id: Date.now().toString()
    };
    setGeneratedTracks(prev => [newTrack, ...prev]);
    setCurrentTrack(newTrack);
    
    // Auto-play the new track
    if (track.audioBuffer && audioContext) {
      playTrack(track);
    }
  };

  const playTrack = (track: AIGeneratedTrack) => {
    if (!track.audioBuffer || !audioContext) return;

    // Stop any currently playing audio
    if (currentAudioSource) {
      currentAudioSource.stop();
    }

    const source = audioContext.createBufferSource();
    source.buffer = track.audioBuffer;
    source.connect(audioContext.destination);
    
    source.onended = () => {
      setIsPlaying(false);
      setCurrentAudioSource(null);
    };

    source.start();
    setCurrentAudioSource(source);
    setIsPlaying(true);
    setCurrentTrack(track);
  };

  const stopAudio = () => {
    if (currentAudioSource) {
      currentAudioSource.stop();
      setCurrentAudioSource(null);
    }
    setIsPlaying(false);
  };

  const deleteTrack = (trackId: string) => {
    setGeneratedTracks(prev => prev.filter(track => track.id !== trackId));
    if (currentTrack?.id === trackId) {
      setCurrentTrack(null);
      stopAudio();
    }
  };

  const exportTrack = async (track: AIGeneratedTrack, format: 'wav' | 'mp3') => {
    if (!track.audioBuffer) return;

    const audioData = track.audioBuffer.getChannelData(0);
    const sampleRate = track.audioBuffer.sampleRate;
    
    // Convert to WAV format
    const wavBuffer = audioToWav(audioData, sampleRate);
    const blob = new Blob([wavBuffer], { type: 'audio/wav' });
    
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
          a.download = `${track.name}_AI_Generated.wav`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const audioToWav = (audioData: Float32Array, sampleRate: number): ArrayBuffer => {
    const buffer = new ArrayBuffer(44 + audioData.length * 2);
    const view = new DataView(buffer);

    // WAV header
    const writeString = (offset: number, string: string) => {
      for (let i = 0; i < string.length; i++) {
        view.setUint8(offset + i, string.charCodeAt(i));
      }
    };

    writeString(0, 'RIFF');
    view.setUint32(4, 36 + audioData.length * 2, true);
    writeString(8, 'WAVE');
    writeString(12, 'fmt ');
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, 1, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true);
    view.setUint16(32, 2, true);
    view.setUint16(34, 16, true);
    writeString(36, 'data');
    view.setUint32(40, audioData.length * 2, true);

    // Convert float to 16-bit PCM
    let offset = 44;
    for (let i = 0; i < audioData.length; i++) {
      const sample = Math.max(-1, Math.min(1, audioData[i]));
      view.setInt16(offset, sample < 0 ? sample * 0x8000 : sample * 0x7FFF, true);
      offset += 2;
    }

    return buffer;
  };

  return (
    <div className="ai-music-app">
      {/* === AI MUSIC CREATION HEADER === */}
      <header className="ai-header">
        <div className="ai-header-content">
          <h1 className="ai-title">🎵 AI Producer Studio</h1>
          <p className="ai-subtitle">Unlimited Music Creation with Professional AI</p>
        </div>
        
        {/* === MAIN NAVIGATION === */}
        <nav className="ai-nav">
          <button 
            className={`nav-tab ${activeTab === 'data' ? 'active' : ''}`}
            onClick={() => setActiveTab('data')}
          >
            🗄️ Data Collection
          </button>
          <button 
            className={`nav-tab ${activeTab === 'generate' ? 'active' : ''}`}
            onClick={() => setActiveTab('generate')}
          >
            🚀 Generate Music
          </button>
          <button 
            className={`nav-tab ${activeTab === 'library' ? 'active' : ''}`}
            onClick={() => setActiveTab('library')}
          >
            📚 Music Library
          </button>
          <button 
            className={`nav-tab ${activeTab === 'styles' ? 'active' : ''}`}
            onClick={() => setActiveTab('styles')}
          >
            🎨 Style Presets
          </button>
        </nav>
      </header>

      {/* === MAIN CONTENT === */}
      <main className="ai-main">
        {activeTab === 'data' && (
          <div className="ai-data-section">
            <div className="section-header">
              <h2>🗄️ Data Collection & Database</h2>
              <p>Building a proper dataset for multi-genre AI music generation</p>
            </div>
            <DataCollection />
          </div>
        )}

        {activeTab === 'generate' && (
          <div className="ai-generate-section">
            <div className="section-header">
              <h2>🎵 Create Unlimited Music</h2>
              <p>Describe your vision and let AI create professional tracks with unlimited instruments</p>
            </div>
            <SimpleAIGeneration onTrackGenerated={handleGeneratedTrack} />
          </div>
        )}

        {activeTab === 'library' && (
          <div className="ai-library-section">
            <div className="section-header">
              <h2>📚 Your AI-Generated Music</h2>
              <p>All your AI-created tracks, ready to play and export</p>
            </div>
            
            {generatedTracks.length === 0 ? (
              <div className="empty-library">
                <div className="empty-icon">🎵</div>
                <h3>No tracks yet</h3>
                <p>Generate your first AI track to see it here!</p>
                <button 
                  className="cta-button"
                  onClick={() => setActiveTab('generate')}
                >
                  Start Creating
                </button>
              </div>
            ) : (
              <div className="tracks-grid">
                {generatedTracks.map(track => (
                  <div 
                    key={track.id} 
                    className={`track-card ${currentTrack?.id === track.id ? 'active' : ''}`}
                  >
                    <div className="track-header">
                      <h3>{track.name}</h3>
                      <span className="track-style">AI Generated</span>
                    </div>
                    
                    <div className="track-info">
                      <p className="track-prompt">{track.prompt}</p>
                      <div className="track-meta">
                        <span>🎵 AI Music</span>
                        <span>⏱️ {Math.round(track.duration / 60)}s</span>
                        <span>👤 Producer AI</span>
                      </div>
                      <span className="track-date">
                        {track.timestamp.toLocaleDateString()}
                      </span>
                    </div>

                    <div className="track-controls">
                      {currentTrack?.id === track.id && isPlaying ? (
                        <button 
                          className="control-button stop"
                          onClick={stopAudio}
                        >
                          ⏹️ Stop
                        </button>
                      ) : (
                        <button 
                          className="control-button play"
                          onClick={() => playTrack(track)}
                        >
                          ▶️ Play
                        </button>
                      )}
                      
                      <button 
                        className="control-button export"
                        onClick={() => exportTrack(track, 'wav')}
                      >
                        💾 Export
                      </button>
                      
                      <button 
                        className="control-button delete"
                        onClick={() => deleteTrack(track.id)}
                      >
                        🗑️ Delete
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'styles' && (
          <div className="ai-styles-section">
            <div className="section-header">
              <h2>🎨 Producer Style Presets</h2>
              <p>Choose from legendary producer styles or create your own</p>
            </div>
            
            <div className="styles-grid">
              <div className="style-card">
                <div className="style-icon">🎤</div>
                <h3>Metro Boomin</h3>
                <p>Trap, 808s, heavy bass, rolling hi-hats</p>
                <span className="style-tags">Trap • Heavy • 808s</span>
              </div>
              
              <div className="style-card">
                <div className="style-icon">🎬</div>
                <h3>Hans Zimmer</h3>
                <p>Cinematic, orchestral, epic, atmospheric</p>
                <span className="style-tags">Cinematic • Orchestral • Epic</span>
              </div>
              
              <div className="style-card">
                <div className="style-icon">🌙</div>
                <h3>Lil Uzi Vert</h3>
                <p>Spacey, melodic, atmospheric trap</p>
                <span className="style-tags">Trap • Spacey • Melodic</span>
              </div>
              
              <div className="style-card">
                <div className="style-icon">⚡</div>
                <h3>Flume</h3>
                <p>Future bass, experimental, clean</p>
                <span className="style-tags">Future Bass • Experimental • Clean</span>
              </div>
              
              <div className="style-card">
                <div className="style-icon">🔥</div>
                <h3>Custom Style</h3>
                <p>Create your own unique producer style</p>
                <span className="style-tags">Custom • Unique • Personal</span>
              </div>
            </div>
          </div>
        )}
      </main>

      {/* === CURRENT TRACK PLAYER === */}
      {currentTrack && (
        <div className="current-track-player">
          <div className="player-info">
            <h4>🎵 Now Playing: {currentTrack.name}</h4>
            <p>AI Generated • Producer AI</p>
          </div>
          
          <div className="player-controls">
            {isPlaying ? (
              <button className="player-button stop" onClick={stopAudio}>
                ⏹️ Stop
              </button>
            ) : (
              <button className="player-button play" onClick={() => playTrack(currentTrack)}>
                ▶️ Play
              </button>
            )}
            
            <button 
              className="player-button export" 
              onClick={() => exportTrack(currentTrack, 'wav')}
            >
              💾 Export WAV
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;