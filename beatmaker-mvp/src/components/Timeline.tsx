import React, { useState, useCallback, useEffect, useRef } from 'react';
import { producerAISystem } from '../utils/musicDatabase';
import { AIStemHelper } from './AIStemHelper';

export interface TimelineTrack {
  id: string;
  name: string;
  type: 'drums' | 'bass' | 'melody' | 'synth' | 'fx' | 'guitar' | 'sample' | 'vocal';
  color: string;
  clips: TimelineClip[];
  volume: number;
  muted: boolean;
  solo: boolean;
}

export interface TimelineClip {
  id: string;
  stemId: string;
  name: string;
  start: number; // in beats
  end: number; // in beats
  duration: number; // in beats
  volume: number;
  producer: string;
  instrument: string;
  bpm: number;
  key: string;
}

export const Timeline: React.FC = () => {
  const [tracks, setTracks] = useState<TimelineTrack[]>([]);
  const [currentBPM, setCurrentBPM] = useState(140);
  const [currentKey, setCurrentKey] = useState('C minor');
  const [playheadPosition, setPlayheadPosition] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [zoom, setZoom] = useState(1);
  const [selectedClip, setSelectedClip] = useState<string | null>(null);
  const [availableStems, setAvailableStems] = useState<any[]>([]);
  const [showAIHelper, setShowAIHelper] = useState(false);
  
  const timelineRef = useRef<HTMLDivElement>(null);
  const playheadRef = useRef<HTMLDivElement>(null);

  // Initialize timeline with default tracks
  useEffect(() => {
    const defaultTracks: TimelineTrack[] = [
      {
        id: 'drums',
        name: 'Drums',
        type: 'drums',
        color: '#ff6b6b',
        clips: [],
        volume: 0.8,
        muted: false,
        solo: false
      },
      {
        id: 'bass',
        name: 'Bass',
        type: 'bass',
        color: '#4ecdc4',
        clips: [],
        volume: 0.7,
        muted: false,
        solo: false
      },
      {
        id: 'melody',
        name: 'Melody',
        type: 'melody',
        color: '#45b7d1',
        clips: [],
        volume: 0.6,
        muted: false,
        solo: false
      },
      {
        id: 'synth',
        name: 'Synth',
        type: 'synth',
        color: '#96ceb4',
        clips: [],
        volume: 0.5,
        muted: false,
        solo: false
      },
      {
        id: 'fx',
        name: 'FX',
        type: 'fx',
        color: '#feca57',
        clips: [],
        volume: 0.4,
        muted: false,
        solo: false
      }
    ];
    setTracks(defaultTracks);
  }, []);

  // Load available stems from Producer-AI system
  useEffect(() => {
    const loadStems = async () => {
      try {
        await producerAISystem.initialize();
        const stats = producerAISystem.getStats();
        // For now, we'll create some mock stems until real data is available
        const mockStems = [
          {
            id: 'metro_drums_001',
            name: 'Metro Drums - Dark Trap',
            producer: 'Metro Boomin',
            instrument: 'drums',
            bpm: 140,
            key: 'C minor',
            mood: 'dark',
            bars: 4
          },
          {
            id: 'pierre_bass_001',
            name: 'Pierre Bass - Dreamy',
            producer: 'Pierre Bourne',
            instrument: 'bass',
            bpm: 140,
            key: 'F# major',
            mood: 'dreamy',
            bars: 2
          },
          {
            id: 'kanye_melody_001',
            name: 'Kanye Melody - Soulful',
            producer: 'Kanye West',
            instrument: 'melody',
            bpm: 120,
            key: 'A minor',
            mood: 'soulful',
            bars: 4
          }
        ];
        setAvailableStems(mockStems);
      } catch (error) {
        console.error('Failed to load stems:', error);
      }
    };
    loadStems();
  }, []);

  const addClipToTrack = useCallback((trackId: string, stem: any, startBeat: number) => {
    const newClip: TimelineClip = {
      id: `clip_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      stemId: stem.id,
      name: stem.name,
      start: startBeat,
      duration: stem.bars * 4, // Convert bars to beats (assuming 4/4 time)
      end: startBeat + (stem.bars * 4),
      volume: 0.8,
      producer: stem.producer,
      instrument: stem.instrument,
      bpm: stem.bpm,
      key: stem.key
    };

    setTracks(prevTracks => 
      prevTracks.map(track => 
        track.id === trackId 
          ? { ...track, clips: [...track.clips, newClip] }
          : track
      )
    );
  }, []);

  const removeClip = useCallback((trackId: string, clipId: string) => {
    setTracks(prevTracks =>
      prevTracks.map(track =>
        track.id === trackId
          ? { ...track, clips: track.clips.filter(clip => clip.id !== clipId) }
          : track
      )
    );
  }, []);

  const updateClipPosition = useCallback((trackId: string, clipId: string, newStart: number) => {
    setTracks(prevTracks =>
      prevTracks.map(track =>
        track.id === trackId
          ? {
              ...track,
              clips: track.clips.map(clip =>
                clip.id === clipId
                  ? { ...clip, start: newStart, end: newStart + clip.duration }
                  : clip
              )
            }
          : track
      )
    );
  }, []);

  const toggleTrackMute = useCallback((trackId: string) => {
    setTracks(prevTracks =>
      prevTracks.map(track =>
        track.id === trackId
          ? { ...track, muted: !track.muted }
          : track
      )
    );
  }, []);

  const handleAIStemGenerated = useCallback((audioBuffer: AudioBuffer, producer: string, stemType: string) => {
    // Create a new stem from AI generation
    const newStem = {
      id: `ai_stem_${Date.now()}`,
      name: `AI ${producer} ${stemType}`,
      producer,
      instrument: stemType,
      bpm: currentBPM,
      key: currentKey,
      audioBuffer,
      duration: audioBuffer.duration,
      bars: Math.ceil(audioBuffer.duration * (currentBPM / 60) / 4) // Convert to bars
    };

    setAvailableStems(prev => [...prev, newStem]);
    
    // Find the appropriate track and add the clip
    const targetTrack = tracks.find(track => track.type === stemType);
    if (targetTrack) {
      addClipToTrack(targetTrack.id, newStem, 0);
    }
  }, [tracks, currentBPM, currentKey, addClipToTrack]);

  const toggleTrackSolo = useCallback((trackId: string) => {
    setTracks(prevTracks =>
      prevTracks.map(track =>
        track.id === trackId
          ? { ...track, solo: !track.solo }
          : track
      )
    );
  }, []);

  const setTrackVolume = useCallback((trackId: string, volume: number) => {
    setTracks(prevTracks =>
      prevTracks.map(track =>
        track.id === trackId
          ? { ...track, volume }
          : track
      )
    );
  }, []);

  const play = useCallback(() => {
    setIsPlaying(true);
    // In a real implementation, this would start audio playback
    console.log('Playing timeline...');
  }, []);

  const pause = useCallback(() => {
    setIsPlaying(false);
    console.log('Paused timeline...');
  }, []);

  const stop = useCallback(() => {
    setIsPlaying(false);
    setPlayheadPosition(0);
    console.log('Stopped timeline...');
  }, []);

  const handleTimelineClick = useCallback((e: React.MouseEvent) => {
    if (timelineRef.current) {
      const rect = timelineRef.current.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const beatsPerPixel = 4 / (rect.width * zoom); // 4 beats per bar
      const newPosition = x * beatsPerPixel;
      setPlayheadPosition(newPosition);
    }
  }, [zoom]);

  const generateFullBeat = useCallback(async () => {
    try {
      console.log('🎵 Generating full beat with Producer-AI...');
      
      // This would use the Arrangement AI to create a full beat
      // For now, we'll create a simple arrangement
      const arrangement = {
        producer: 'Metro Boomin',
        bpm: currentBPM,
        key: currentKey,
        sections: [
          { name: 'intro', start: 0, end: 16, stems: [] },
          { name: 'verse', start: 16, end: 48, stems: ['drums', 'bass'] },
          { name: 'hook', start: 48, end: 64, stems: ['drums', 'bass', 'melody'] },
          { name: 'verse2', start: 64, end: 96, stems: ['drums', 'bass'] },
          { name: 'hook', start: 96, end: 112, stems: ['drums', 'bass', 'melody'] },
          { name: 'outro', start: 112, end: 128, stems: ['drums'] }
        ]
      };

      console.log('✅ Generated arrangement:', arrangement);
      
      // Clear existing clips and add new ones based on arrangement
      setTracks(prevTracks =>
        prevTracks.map(track => ({ ...track, clips: [] }))
      );

      // Add clips based on arrangement
      arrangement.sections.forEach(section => {
        section.stems.forEach(stemType => {
          const track = tracks.find(t => t.type === stemType);
          if (track && availableStems.length > 0) {
            const stem = availableStems.find(s => s.instrument === stemType);
            if (stem) {
              addClipToTrack(track.id, stem, section.start);
            }
          }
        });
      });

    } catch (error) {
      console.error('Failed to generate full beat:', error);
    }
  }, [currentBPM, currentKey, tracks, availableStems, addClipToTrack]);

  return (
    <div className="timeline">
      <div className="timeline-header">
        <h2>🎵 Producer Timeline</h2>
        <div className="timeline-controls">
          <div className="bpm-control">
            <label>BPM:</label>
            <input
              type="number"
              value={currentBPM}
              onChange={(e) => setCurrentBPM(Number(e.target.value))}
              min="60"
              max="200"
              className="bpm-input"
            />
          </div>
          <div className="key-control">
            <label>Key:</label>
            <select
              value={currentKey}
              onChange={(e) => setCurrentKey(e.target.value)}
              className="key-select"
            >
              <option value="C minor">C minor</option>
              <option value="C# minor">C# minor</option>
              <option value="D minor">D minor</option>
              <option value="D# minor">D# minor</option>
              <option value="E minor">E minor</option>
              <option value="F minor">F minor</option>
              <option value="F# minor">F# minor</option>
              <option value="G minor">G minor</option>
              <option value="G# minor">G# minor</option>
              <option value="A minor">A minor</option>
              <option value="A# minor">A# minor</option>
              <option value="B minor">B minor</option>
              <option value="C major">C major</option>
              <option value="C# major">C# major</option>
              <option value="D major">D major</option>
              <option value="D# major">D# major</option>
              <option value="E major">E major</option>
              <option value="F major">F major</option>
              <option value="F# major">F# major</option>
              <option value="G major">G major</option>
              <option value="G# major">G# major</option>
              <option value="A major">A major</option>
              <option value="A# major">A# major</option>
              <option value="B major">B major</option>
            </select>
          </div>
          <div className="transport-controls">
            <button onClick={play} disabled={isPlaying} className="play-button">
              ▶️
            </button>
            <button onClick={pause} disabled={!isPlaying} className="pause-button">
              ⏸️
            </button>
            <button onClick={stop} className="stop-button">
              ⏹️
            </button>
          </div>
          <button onClick={generateFullBeat} className="generate-button">
            🤖 Generate Full Beat
          </button>
          <button 
            onClick={() => setShowAIHelper(!showAIHelper)} 
            className={`ai-helper-button ${showAIHelper ? 'active' : ''}`}
          >
            {showAIHelper ? '🎹 Hide AI Helper' : '🎹 AI Helper'}
          </button>
        </div>
      </div>

      {showAIHelper && (
        <div className="ai-helper-section">
          <AIStemHelper onStemGenerated={handleAIStemGenerated} />
        </div>
      )}

      <div className="timeline-content">
        <div className="track-list">
          {tracks.map(track => (
            <div key={track.id} className="track">
              <div className="track-header">
                <div className="track-info">
                  <div 
                    className="track-color" 
                    style={{ backgroundColor: track.color }}
                  ></div>
                  <span className="track-name">{track.name}</span>
                </div>
                <div className="track-controls">
                  <button
                    onClick={() => toggleTrackSolo(track.id)}
                    className={`solo-button ${track.solo ? 'active' : ''}`}
                  >
                    S
                  </button>
                  <button
                    onClick={() => toggleTrackMute(track.id)}
                    className={`mute-button ${track.muted ? 'active' : ''}`}
                  >
                    M
                  </button>
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.1"
                    value={track.volume}
                    onChange={(e) => setTrackVolume(track.id, Number(e.target.value))}
                    className="volume-slider"
                  />
                </div>
              </div>
              <div className="track-clips">
                {track.clips.map(clip => (
                  <div
                    key={clip.id}
                    className={`clip ${selectedClip === clip.id ? 'selected' : ''}`}
                    style={{
                      left: `${(clip.start / 4) * 100}%`,
                      width: `${(clip.duration / 4) * 100}%`,
                      backgroundColor: track.color
                    }}
                    onClick={() => setSelectedClip(clip.id)}
                    onDoubleClick={() => removeClip(track.id, clip.id)}
                  >
                    <span className="clip-name">{clip.name}</span>
                    <span className="clip-producer">{clip.producer}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>

        <div 
          ref={timelineRef}
          className="timeline-grid"
          onClick={handleTimelineClick}
        >
          <div 
            ref={playheadRef}
            className="playhead"
            style={{ left: `${(playheadPosition / 4) * 100}%` }}
          ></div>
          
          {/* Timeline grid lines */}
          {Array.from({ length: 32 }, (_, i) => (
            <div
              key={i}
              className={`grid-line ${i % 4 === 0 ? 'bar-line' : 'beat-line'}`}
              style={{ left: `${(i / 4) * 100}%` }}
            >
              {i % 4 === 0 && <span className="bar-number">{Math.floor(i / 4) + 1}</span>}
            </div>
          ))}
        </div>
      </div>

      <div className="stem-library">
        <h3>🎵 Available Stems</h3>
        <div className="stem-grid">
          {availableStems.map(stem => (
            <div
              key={stem.id}
              className="stem-item"
              onClick={() => {
                const track = tracks.find(t => t.type === stem.instrument);
                if (track) {
                  addClipToTrack(track.id, stem, playheadPosition);
                }
              }}
            >
              <div className="stem-info">
                <span className="stem-name">{stem.name}</span>
                <span className="stem-producer">{stem.producer}</span>
                <span className="stem-details">{stem.bpm} BPM • {stem.key}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
