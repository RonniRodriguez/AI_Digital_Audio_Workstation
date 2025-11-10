import React, { useState, useCallback } from 'react';
import { aiMusicGenerator, AIGeneratedTrack } from '../utils/aiMusicGenerator';

export interface SimpleAIGenerationProps {
  onTrackGenerated: (track: AIGeneratedTrack) => void;
}

export const SimpleAIGeneration: React.FC<SimpleAIGenerationProps> = ({ onTrackGenerated }) => {
  const [selectedProducer, setSelectedProducer] = useState('metro');
  const [trackDuration, setTrackDuration] = useState(120);
  const [isGenerating, setIsGenerating] = useState(false);
  const [generationLog, setGenerationLog] = useState<string[]>([]);

  const addToLog = useCallback((message: string) => {
    setGenerationLog(prev => [...prev, `[${new Date().toLocaleTimeString()}] ${message}`]);
  }, []);

  const handleGenerate = useCallback(async () => {
    setIsGenerating(true);
    addToLog('🚀 Starting AI generation...');
    addToLog(`🎵 Producer: ${selectedProducer}`);
    addToLog(`⏱️ Duration: ${trackDuration}s`);

    try {
      addToLog('🤖 Loading AI model...');
      await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate model loading
      
      addToLog('🎼 Generating full-length track...');
      console.log('🎵 Calling aiMusicGenerator.generateFullTrack...');
      
      // Test the generator first
      const generatorWorking = aiMusicGenerator.testGenerator();
      console.log('🧪 Generator test result:', generatorWorking);
      
      const track = await aiMusicGenerator.generateFullTrack(selectedProducer, trackDuration);
      
      console.log('🎵 Track received from generator:', {
        hasTrack: !!track,
        hasAudioBuffer: !!track?.audioBuffer,
        trackId: track?.id,
        trackName: track?.name
      });
      
      addToLog('✅ Track generated successfully!');
      addToLog(`🎵 Track: ${track.name}`);
      addToLog(`⏱️ Duration: ${track.duration}s`);
      
      onTrackGenerated(track);
      
    } catch (error) {
      console.error('Generation failed:', error);
      addToLog(`❌ Generation failed: ${error}`);
    } finally {
      setIsGenerating(false);
    }
  }, [selectedProducer, trackDuration, addToLog, onTrackGenerated]);

  return (
    <div className="simple-ai-generation">
      <div className="ai-header">
        <h2>🎵 AI Music Generator</h2>
        <p>Generate full-length tracks using producer presets</p>
      </div>

      {/* Producer Selection */}
      <div className="producer-selection">
        <h3>🎵 Choose Producer Style</h3>
        <select
          value={selectedProducer}
          onChange={(e) => setSelectedProducer(e.target.value)}
          disabled={isGenerating}
          className="producer-select"
        >
          <option value="metro">Metro Boomin - Dark Trap</option>
          <option value="pierre">Pierre Bourne - Dreamy</option>
          <option value="kanye">Kanye West - Soulful</option>
          <option value="tm88">TM88 - Aggressive</option>
          <option value="wheezy">Wheezy - Spacey</option>
          <option value="tay_keith">Tay Keith - Memphis Bounce</option>
          <option value="southside">Southside - Hard Trap</option>
          <option value="murda">Murda Beatz - Bouncy</option>
          <option value="opium">Opium - Experimental</option>
          <option value="mike_dean">Mike Dean - Analog</option>
        </select>
      </div>

      {/* Duration Control */}
      <div className="duration-control">
        <h3>⏱️ Track Duration</h3>
        <div className="duration-slider">
          <input
            type="range"
            min="30"
            max="300"
            value={trackDuration}
            onChange={(e) => setTrackDuration(Number(e.target.value))}
            disabled={isGenerating}
            className="duration-range"
          />
          <span className="duration-display">{trackDuration}s</span>
        </div>
      </div>


      {/* Generation Controls */}
      <div className="generation-controls">
        <button
          onClick={handleGenerate}
          disabled={isGenerating}
          className="generate-button"
        >
          {isGenerating ? '🤖 Generating...' : '🚀 Generate Full Track'}
        </button>
      </div>

      {/* Generation Log */}
      <div className="generation-log">
        <h3>📊 Generation Log</h3>
        <div className="log-content">
          {generationLog.map((log, index) => (
            <div key={index} className="log-entry">
              {log}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

