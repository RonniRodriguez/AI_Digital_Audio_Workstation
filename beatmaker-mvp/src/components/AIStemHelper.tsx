import React, { useState, useCallback } from 'react';
import { aiMusicGenerator, AIStemRequest } from '../utils/aiMusicGenerator';

export interface AIStemHelperProps {
  onStemGenerated: (stem: AudioBuffer, producer: string, stemType: string) => void;
}

export const AIStemHelper: React.FC<AIStemHelperProps> = ({ onStemGenerated }) => {
  const [selectedProducer, setSelectedProducer] = useState('metro');
  const [selectedStemType, setSelectedStemType] = useState<'drums' | 'bass' | 'synths' | 'fx'>('drums');
  const [stemDuration, setStemDuration] = useState(4);
  const [bpm, setBpm] = useState(140);
  const [key, setKey] = useState('C major');
  const [isGenerating, setIsGenerating] = useState(false);
  const [generationLog, setGenerationLog] = useState<string[]>([]);

  const addToLog = useCallback((message: string) => {
    setGenerationLog(prev => [...prev, `[${new Date().toLocaleTimeString()}] ${message}`]);
  }, []);

  const handleGenerateStem = useCallback(async () => {
    setIsGenerating(true);
    addToLog(`🎹 Generating ${selectedProducer} ${selectedStemType}...`);
    addToLog(`⏱️ Duration: ${stemDuration}s, BPM: ${bpm}, Key: ${key}`);

    try {
      const request: AIStemRequest = {
        producer: selectedProducer,
        stemType: selectedStemType,
        duration: stemDuration,
        bpm,
        key
      };

      const stem = await aiMusicGenerator.generateStem(request);
      
      addToLog('✅ Stem generated successfully!');
      onStemGenerated(stem, selectedProducer, selectedStemType);
      
    } catch (error) {
      console.error('Stem generation failed:', error);
      addToLog(`❌ Generation failed: ${error}`);
    } finally {
      setIsGenerating(false);
    }
  }, [selectedProducer, selectedStemType, stemDuration, bpm, key, addToLog, onStemGenerated]);

  const producers = aiMusicGenerator.getAvailableProducers();
  const stemTypes = aiMusicGenerator.getAvailableStemTypes();

  return (
    <div className="ai-stem-helper">
      <div className="stem-helper-header">
        <h3>🤖 AI Stem Helper</h3>
        <p>Generate individual instruments for your timeline</p>
      </div>

      <div className="stem-controls">
        <div className="control-group">
          <label htmlFor="producer">🎵 Producer Style:</label>
          <select
            id="producer"
            value={selectedProducer}
            onChange={(e) => setSelectedProducer(e.target.value)}
            disabled={isGenerating}
            className="producer-select"
          >
            {producers.map(producer => (
              <option key={producer} value={producer}>
                {producer.charAt(0).toUpperCase() + producer.slice(1).replace('_', ' ')}
              </option>
            ))}
          </select>
        </div>

        <div className="control-group">
          <label htmlFor="stemType">🎵 Instrument Type:</label>
          <select
            id="stemType"
            value={selectedStemType}
            onChange={(e) => setSelectedStemType(e.target.value as any)}
            disabled={isGenerating}
            className="stem-select"
          >
            {stemTypes.map(stem => (
              <option key={stem} value={stem}>
                {stem.charAt(0).toUpperCase() + stem.slice(1)}
              </option>
            ))}
          </select>
        </div>

        <div className="control-group">
          <label htmlFor="duration">⏱️ Duration (seconds):</label>
          <input
            id="duration"
            type="range"
            min="1"
            max="16"
            value={stemDuration}
            onChange={(e) => setStemDuration(Number(e.target.value))}
            disabled={isGenerating}
            className="duration-range"
          />
          <span className="duration-display">{stemDuration}s</span>
        </div>

        <div className="control-group">
          <label htmlFor="bpm">🎼 BPM:</label>
          <input
            id="bpm"
            type="range"
            min="60"
            max="200"
            value={bpm}
            onChange={(e) => setBpm(Number(e.target.value))}
            disabled={isGenerating}
            className="bpm-range"
          />
          <span className="bpm-display">{bpm}</span>
        </div>

        <div className="control-group">
          <label htmlFor="key">🎹 Key:</label>
          <select
            id="key"
            value={key}
            onChange={(e) => setKey(e.target.value)}
            disabled={isGenerating}
            className="key-select"
          >
            <option value="C major">C Major</option>
            <option value="C minor">C Minor</option>
            <option value="G major">G Major</option>
            <option value="G minor">G Minor</option>
            <option value="D major">D Major</option>
            <option value="D minor">D Minor</option>
            <option value="A major">A Major</option>
            <option value="A minor">A Minor</option>
            <option value="E major">E Major</option>
            <option value="E minor">E Minor</option>
            <option value="F major">F Major</option>
            <option value="F minor">F Minor</option>
          </select>
        </div>

        <button
          onClick={handleGenerateStem}
          disabled={isGenerating}
          className="generate-stem-button"
        >
          {isGenerating ? '🤖 Generating...' : '🎹 Generate Stem'}
        </button>
      </div>

      <div className="stem-log">
        <h4>📊 Generation Log</h4>
        <div className="log-content">
          {generationLog.slice(-5).map((log, index) => (
            <div key={index} className="log-entry">
              {log}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};


