import React, { useState, useCallback, useEffect } from 'react';
import { producerAISystem, StemFile, FullBeat } from '../utils/musicDatabase';

export const DataCollection: React.FC = () => {
  const [isCollecting, setIsCollecting] = useState(false);
  const [collectionLog, setCollectionLog] = useState<string[]>([]);
  const [dbStats, setDbStats] = useState<any>(null);
  const [selectedGenre, setSelectedGenre] = useState<string>('all');
  const [selectedInstrument, setSelectedInstrument] = useState<string>('all');

  const addToLog = useCallback((message: string) => {
    setCollectionLog(prev => [...prev, `[${new Date().toLocaleTimeString()}] ${message}`]);
  }, []);

  const handleStartCollection = useCallback(async () => {
    setIsCollecting(true);
    addToLog('🎵 Starting PRODUCER-AI data collection...');
    addToLog('📊 Collecting producer-style stems and full beats');
    addToLog('🎯 Sources: Metro, Pierre, Kanye, Wheezy, TM88, Opium style packs');
    addToLog('⚖️ Legal compliance: Royalty-free sources only');
    addToLog('⏱️ This will take a few minutes to collect and tag data...');
    
    try {
      await producerAISystem.startDataCollection();
      
      addToLog('🎉 Data collection completed!');
      addToLog('🧠 Producer-AI system ready for training!');
      
      // Update stats
      const stats = producerAISystem.getStats();
      setDbStats(stats);
      
      addToLog(`📁 Total stems collected: ${stats.totalStems}`);
      addToLog(`🎵 Full beats collected: ${stats.totalBeats}`);
      addToLog(`💾 Real files downloaded: ${stats.downloadedFiles}`);
      addToLog(`📊 Total downloaded size: ${stats.totalDownloadedSizeMB} MB`);
      addToLog(`🎹 Producers: ${Object.keys(stats.producers).join(', ')}`);
      addToLog(`🎵 Instruments: ${Object.keys(stats.instruments).join(', ')}`);
      addToLog('✅ Producer-AI system is ready! You can now generate producer-style beats.');
      
    } catch (error) {
      console.error('Data collection failed:', error);
      addToLog(`❌ Data collection failed: ${error}`);
    } finally {
      setIsCollecting(false);
    }
  }, [addToLog]);

  const handleQueryData = useCallback(() => {
    if (!dbStats) {
      addToLog('❌ No data collected yet. Start collection first.');
      return;
    }

    addToLog('🔍 Querying database...');
    
    if (selectedGenre !== 'all') {
      const files = musicDatabase.getFilesByGenre(selectedGenre);
      addToLog(`📊 Found ${files.length} files in genre: ${selectedGenre}`);
      
      // Show sample files
      files.slice(0, 5).forEach((item, index) => {
        addToLog(`  ${index + 1}. ${item.file.filename} - ${item.metadata.instrument} (${item.metadata.style.join(', ')})`);
      });
    }
    
    if (selectedInstrument !== 'all') {
      const files = musicDatabase.getFilesByInstrument(selectedInstrument);
      addToLog(`🎹 Found ${files.length} files for instrument: ${selectedInstrument}`);
    }
  }, [selectedGenre, selectedInstrument, dbStats, addToLog]);

  const handleShowStats = useCallback(() => {
    if (!dbStats) {
      addToLog('❌ No data collected yet. Start collection first.');
      return;
    }

    addToLog('📊 DATABASE STATISTICS:');
    addToLog(`📁 Total Files: ${dbStats.totalFiles}`);
    addToLog(`🏷️ Total Metadata: ${dbStats.totalMetadata}`);
    addToLog(`💾 Real Files Downloaded: ${dbStats.downloadedFiles}`);
    addToLog(`📊 Total Downloaded Size: ${dbStats.totalDownloadedSizeMB} MB`);
    addToLog(`🎵 Genres: ${JSON.stringify(dbStats.genres)}`);
    addToLog(`🎹 Instruments: ${JSON.stringify(dbStats.instruments)}`);
    addToLog(`🎨 Top Styles: ${Object.entries(dbStats.styles).slice(0, 5).map(([style, count]) => `${style}(${count})`).join(', ')}`);
  }, [dbStats, addToLog]);

  useEffect(() => {
    const initializeDatabase = async () => {
          addToLog('🎵 Producer-AI System initializing...');
    await producerAISystem.initialize();
    
    const storageInfo = producerAISystem.getStorageInfo();
    if (storageInfo.hasData) {
      addToLog(`💾 Found saved data: ${storageInfo.stems} stems, ${storageInfo.fullBeats} full beats`);
      addToLog(`📅 Last saved: ${new Date(storageInfo.lastSaved).toLocaleString()}`);
      
      // Update stats with loaded data
      const stats = producerAISystem.getStats();
      setDbStats(stats);
    } else {
      addToLog('📁 No saved data found - ready for first collection');
    }
    
    addToLog('📊 Ready to collect producer-style stems and full beats');
    addToLog('🎯 Producers: Metro, Pierre, Kanye, Wheezy, TM88, Opium');
    addToLog('🎹 Instruments: drums, bass, melody, synth, fx, guitar, sample, vocal');
    addToLog('💾 All data is automatically saved and persists across sessions!');
    };
    
    initializeDatabase();
  }, [addToLog]);

  return (
    <div className="data-collection">
      <div className="collection-header">
        <h2>🎵 Producer-AI System & Data Collection</h2>
        <p>Building a two-part AI system: Stem Creation + Arrangement for producer-style beats</p>
      </div>

      {/* Collection Controls */}
      <div className="collection-section">
        <h3>📥 Data Collection</h3>
        <div className="collection-controls">
          <button 
            onClick={handleStartCollection}
            disabled={isCollecting}
            className="collect-button"
          >
            {isCollecting ? '🔄 Collecting...' : '🎵 Start Producer Data Collection'}
          </button>
          
          <button 
            onClick={handleShowStats}
            disabled={!dbStats}
            className="stats-button"
          >
            📊 Show Producer-AI Stats
          </button>
          
          <button 
            onClick={() => {
              const storageInfo = producerAISystem.getStorageInfo();
              if (storageInfo.hasData) {
                addToLog(`💾 Storage Info: ${storageInfo.size} bytes, last saved: ${new Date(storageInfo.lastSaved).toLocaleString()}`);
              } else {
                addToLog('📁 No data saved yet');
              }
            }}
            className="storage-button"
          >
            💾 Storage Info
          </button>
          
          <button 
            onClick={async () => {
              if (confirm('Are you sure you want to clear all data? This cannot be undone.')) {
                await producerAISystem.clearAllData();
                setDbStats(null);
                addToLog('🗑️ All data cleared');
                addToLog('💡 Now you can start fresh with the new Producer-AI system!');
              }
            }}
            disabled={!dbStats}
            className="clear-button"
          >
            🗑️ Clear All Data
          </button>
        </div>
      </div>

      {/* Data Querying */}
      {dbStats && (
        <div className="query-section">
          <h3>🔍 Query Database</h3>
          <div className="query-controls">
            <div className="filter-group">
              <label>Genre:</label>
              <select 
                value={selectedGenre} 
                onChange={(e) => setSelectedGenre(e.target.value)}
                className="filter-select"
              >
                <option value="all">All Genres</option>
                <option value="trap">Trap</option>
                <option value="hip-hop">Hip-Hop</option>
                <option value="house">House</option>
                <option value="edm">EDM</option>
                <option value="rock">Rock</option>
                <option value="hybrid">Hybrid</option>
              </select>
            </div>
            
            <div className="filter-group">
              <label>Instrument:</label>
              <select 
                value={selectedInstrument} 
                onChange={(e) => setSelectedInstrument(e.target.value)}
                className="filter-select"
              >
                <option value="all">All Instruments</option>
                <option value="drums">Drums</option>
                <option value="bass">Bass</option>
                <option value="synth">Synth</option>
                <option value="guitar">Guitar</option>
                <option value="vocal">Vocal</option>
                <option value="fx">FX</option>
                <option value="piano">Piano</option>
                <option value="lead">Lead</option>
              </select>
            </div>
            
            <button 
              onClick={handleQueryData}
              className="query-button"
            >
              🔍 Query Data
            </button>
          </div>
        </div>
      )}

      {/* Database Info */}
      {dbStats && (
        <div className="database-info">
          <h3>📊 Database Overview</h3>
          <div className="stats-grid">
            <div className="stat-item">
              <h4>📁 Files</h4>
              <p>{dbStats.totalFiles}</p>
            </div>
            <div className="stat-item">
              <h4>🏷️ Metadata</h4>
              <p>{dbStats.totalMetadata}</p>
            </div>
            <div className="stat-item">
              <h4>🎵 Genres</h4>
              <p>{Object.keys(dbStats.genres).length}</p>
            </div>
            <div className="stat-item">
              <h4>🎹 Instruments</h4>
              <p>{Object.keys(dbStats.instruments).length}</p>
            </div>
            <div className="stat-item">
              <h4>💾 Downloaded Files</h4>
              <p>{dbStats.downloadedFiles}</p>
            </div>
            <div className="stat-item">
              <h4>📊 Total Size</h4>
              <p>{dbStats.totalDownloadedSizeMB} MB</p>
            </div>
          </div>
          
          <div className="genre-breakdown">
            <h4>🎵 Genre Breakdown:</h4>
            {Object.entries(dbStats.genres).map(([genre, count]) => (
              <div key={genre} className="genre-item">
                <span className="genre-name">{genre}:</span>
                <span className="genre-count">{count} files</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Collection Log */}
      <div className="collection-log">
        <h3>📊 Collection Log</h3>
        <div className="log-content">
          {collectionLog.map((log, index) => (
            <div key={index} className="log-entry">
              {log}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
