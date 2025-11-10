import React, { useState, useEffect, useCallback } from 'react';
import { datasetCollector, DatasetConfig, CollectionProgress } from '../utils/datasetCollector';

export const DatasetCollection: React.FC = () => {
  const [config, setConfig] = useState<DatasetConfig | null>(null);
  const [progress, setProgress] = useState<CollectionProgress | null>(null);
  const [isCollecting, setIsCollecting] = useState(false);
  const [datasetStats, setDatasetStats] = useState<any>(null);
  const [logs, setLogs] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);

  // Fallback render if there's an error
  if (error) {
    return (
      <div className="dataset-collection">
        <div className="collection-header">
          <h2>🎵 20GB Producer Dataset Collection</h2>
          <p>Building the ultimate hip-hop producer dataset for AI training</p>
        </div>
        <div style={{ padding: '2rem', textAlign: 'center' }}>
          <h3>❌ Error Loading Dataset Collection</h3>
          <p>{error}</p>
          <button onClick={() => window.location.reload()}>🔄 Reload Page</button>
        </div>
      </div>
    );
  }

  const addToLog = useCallback((message: string) => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs(prev => [...prev, `[${timestamp}] ${message}`]);
  }, []);

  useEffect(() => {
    try {
      // Initialize config and stats
      const initialConfig = datasetCollector.getConfig();
      const initialStats = datasetCollector.getDatasetStats();
      const initialProgress = datasetCollector.getProgress();
      
      setConfig(initialConfig);
      setDatasetStats(initialStats);
      setProgress(initialProgress);
      
      // Set up callbacks for progress tracking
      datasetCollector.setProgressCallback((progress) => {
        setProgress(progress);
      });
      
      datasetCollector.setLogCallback((message) => {
        addToLog(message);
      });
      
      addToLog('🎵 20GB Producer Dataset Collection System Ready');
      addToLog(`📊 Target: ${initialStats.totalSizeGB.toFixed(1)}GB across ${initialStats.totalFiles} files`);
      addToLog(`🎯 Producers: ${initialConfig.producers.length} (Metro, Pierre, Kanye, etc.)`);
    } catch (error) {
      console.error('Error initializing DatasetCollection:', error);
      setError(`Failed to initialize: ${error}`);
    }
  }, [addToLog]);

  const handleStartCollection = useCallback(async () => {
    if (isCollecting) return;
    
    setIsCollecting(true);
    addToLog('🚀 Starting 20GB dataset collection...');
    addToLog('📁 Creating folder structure...');
    
    try {
      await datasetCollector.startCollection();
      addToLog('✅ Dataset collection completed successfully!');
      addToLog('🎵 Ready for Producer-AI training!');
    } catch (error) {
      addToLog(`❌ Collection failed: ${error}`);
    } finally {
      setIsCollecting(false);
    }
  }, [isCollecting, addToLog]);

  const handleShowStats = useCallback(() => {
    if (!datasetStats) return;
    
    addToLog('📊 === DATASET STATISTICS ===');
    addToLog(`Total Size: ${datasetStats.totalSizeGB.toFixed(1)}GB`);
    addToLog(`Total Files: ${datasetStats.totalFiles.toLocaleString()}`);
    addToLog(`Loops: ${datasetStats.breakdown.loops.count.toLocaleString()} (${datasetStats.breakdown.loops.sizeMB.toFixed(1)}MB)`);
    addToLog(`MIDI: ${datasetStats.breakdown.midi.count.toLocaleString()} (${datasetStats.breakdown.midi.sizeMB.toFixed(1)}MB)`);
    addToLog(`Full Beats: ${datasetStats.breakdown.fullBeats.count.toLocaleString()} (${datasetStats.breakdown.fullBeats.sizeMB.toFixed(1)}MB)`);
    addToLog(`Templates: ${datasetStats.breakdown.templates.count.toLocaleString()} (${datasetStats.breakdown.templates.sizeMB.toFixed(1)}MB)`);
    addToLog(`Augmented: ${datasetStats.breakdown.augmented.count.toLocaleString()} (${datasetStats.breakdown.augmented.sizeMB.toFixed(1)}MB)`);
    
    addToLog('🎯 === PRODUCER BREAKDOWN ===');
    datasetStats.producers.forEach((producer: any) => {
      addToLog(`${producer.name}: ${producer.loops} loops, ${producer.midi} MIDI, ${producer.fullBeats} full beats (${producer.totalSizeMB.toFixed(1)}MB)`);
    });
  }, [datasetStats, addToLog]);

  const handleShowFolderStructure = useCallback(() => {
    if (!config) return;
    
    addToLog('📁 === FOLDER STRUCTURE ===');
    addToLog(`${config.folderStructure.basePath}/`);
    addToLog(`├── ${config.folderStructure.stems}/`);
    addToLog(`├── ${config.folderStructure.midi}/`);
    addToLog(`├── ${config.folderStructure.fullBeats}/`);
    addToLog(`├── ${config.folderStructure.arrangementTemplates}/`);
    addToLog(`└── ${config.folderStructure.augmented}/`);
    
    addToLog('🎵 === PRODUCER SUBDIRECTORIES ===');
    config.producers.forEach(producer => {
      const producerName = producer.name.toLowerCase().replace(/\s+/g, '_');
      addToLog(`${config.folderStructure.stems}/${producerName}/`);
      addToLog(`│   ├── drums/ (${Math.floor(producer.loops / 4)} files)`);
      addToLog(`│   ├── bass/ (${Math.floor(producer.loops / 4)} files)`);
      addToLog(`│   ├── synth/ (${Math.floor(producer.loops / 4)} files)`);
      addToLog(`│   └── fx/ (${Math.floor(producer.loops / 4)} files)`);
      addToLog(`${config.folderStructure.midi}/${producerName}/ (${producer.midi} files)`);
      addToLog(`${config.folderStructure.fullBeats}/${producerName}/ (${producer.fullBeats} files)`);
    });
  }, [config, addToLog]);

  const handleClearLogs = useCallback(() => {
    setLogs([]);
    addToLog('🗑️ Logs cleared');
  }, [addToLog]);

  // Show loading state if data isn't loaded yet
  if (!config || !datasetStats) {
    return (
      <div className="dataset-collection">
        <div className="collection-header">
          <h2>🎵 20GB Producer Dataset Collection</h2>
          <p>Building the ultimate hip-hop producer dataset for AI training</p>
        </div>
        <div style={{ padding: '2rem', textAlign: 'center' }}>
          <h3>🔄 Loading Dataset Collection System...</h3>
          <p>Please wait while we initialize the 20GB dataset collection system.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="dataset-collection">
      <div className="collection-header">
        <h2>🎵 20GB Producer Dataset Collection</h2>
        <p>Building the ultimate hip-hop producer dataset for AI training</p>
      </div>

      {/* Dataset Overview */}
      <div className="dataset-overview">
        <h3>📊 Dataset Overview</h3>
        {datasetStats && (
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-value">{datasetStats.totalSizeGB.toFixed(1)}GB</div>
              <div className="stat-label">Total Size</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{datasetStats.totalFiles.toLocaleString()}</div>
              <div className="stat-label">Total Files</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{config?.producers.length || 0}</div>
              <div className="stat-label">Producers</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{datasetStats.breakdown.loops.count.toLocaleString()}</div>
              <div className="stat-label">Loops/Stems</div>
            </div>
          </div>
        )}
      </div>

      {/* Producer Breakdown */}
      <div className="producer-breakdown">
        <h3>🎯 Producer Distribution</h3>
        <div className="producer-grid">
          {config?.producers.map((producer, index) => (
            <div key={producer.name} className="producer-card">
              <div className="producer-name">{producer.name}</div>
              <div className="producer-stats">
                <span>{producer.loops} loops</span>
                <span>{producer.midi} MIDI</span>
                <span>{producer.fullBeats} beats</span>
              </div>
              <div className="producer-size">
                {((producer.loops * producer.avgLoopSizeMB) + (producer.fullBeats * producer.avgFullBeatSizeMB)).toFixed(1)}MB
              </div>
              <div className="producer-tags">
                {producer.styleTags.slice(0, 3).map(tag => (
                  <span key={tag} className="style-tag">{tag}</span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Collection Controls */}
      <div className="collection-section">
        <h3>🚀 Collection Controls</h3>
        <div className="collection-controls">
          <button 
            onClick={handleStartCollection}
            disabled={isCollecting}
            className="collect-button"
          >
            {isCollecting ? '🔄 Collecting...' : '🎵 Start 20GB Collection'}
          </button>
          
          <button 
            onClick={handleShowStats}
            disabled={!datasetStats}
            className="stats-button"
          >
            📊 Show Detailed Stats
          </button>
          
          <button 
            onClick={handleShowFolderStructure}
            disabled={!config}
            className="folder-button"
          >
            📁 Show Folder Structure
          </button>
          
          <button 
            onClick={handleClearLogs}
            className="clear-button"
          >
            🗑️ Clear Logs
          </button>
        </div>
      </div>

      {/* Progress Display */}
      {progress && (
        <div className="progress-section">
          <h3>📈 Collection Progress</h3>
          <div className="progress-info">
            <div className="progress-item">
              <span className="progress-label">Current Producer:</span>
              <span className="progress-value">{progress.currentProducer || 'Not started'}</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Current Phase:</span>
              <span className="progress-value">{progress.currentPhase || 'Not started'}</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Files Collected:</span>
              <span className="progress-value">{progress.filesCollected.toLocaleString()} / {progress.totalFiles.toLocaleString()}</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Size Collected:</span>
              <span className="progress-value">{progress.sizeCollectedMB.toFixed(1)}MB / {progress.totalSizeMB.toFixed(1)}MB</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Status:</span>
              <span className="progress-value">{progress.status}</span>
            </div>
          </div>
          
          {progress.filesCollected > 0 && (
            <div className="progress-bar">
              <div 
                className="progress-fill"
                style={{ width: `${(progress.filesCollected / progress.totalFiles) * 100}%` }}
              ></div>
            </div>
          )}
        </div>
      )}

      {/* Collection Log */}
      <div className="collection-log">
        <h3>📝 Collection Log</h3>
        <div className="log-content">
          {logs.map((log, index) => (
            <div key={index} className="log-entry">
              {log}
            </div>
          ))}
        </div>
      </div>

      {/* Technical Notes */}
      <div className="technical-notes">
        <h3>🔧 Technical Implementation Notes</h3>
        <div className="notes-grid">
          <div className="note-card">
            <h4>📁 Folder Structure</h4>
            <p>Organized by producer and instrument type for easy AI training</p>
          </div>
          <div className="note-card">
            <h4>🎵 Audio Format</h4>
            <p>WAV files, 16kHz for training efficiency, 1-2 bar loops</p>
          </div>
          <div className="note-card">
            <h4>🔄 Augmentation</h4>
            <p>20% loops, 10% full beats augmented with pitch/time changes</p>
          </div>
          <div className="note-card">
            <h4>💾 Storage</h4>
            <p>Optimized for MacBook Air M2 with lazy loading and batch processing</p>
          </div>
        </div>
      </div>
    </div>
  );
};
