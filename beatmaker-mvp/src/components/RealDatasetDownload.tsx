import React, { useState, useEffect, useCallback } from 'react';
import { realDatasetDownloader, DownloadProgress } from '../utils/realDatasetDownloader';

export const RealDatasetDownload: React.FC = () => {
  const [progress, setProgress] = useState<DownloadProgress | null>(null);
  const [isDownloading, setIsDownloading] = useState(false);
  const [downloadStats, setDownloadStats] = useState<any>(null);
  const [logs, setLogs] = useState<string[]>([]);
  const [browserSupported, setBrowserSupported] = useState(true);
  const [config, setConfig] = useState<any>(null);

  const addToLog = useCallback((message: string) => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs(prev => [...prev, `[${timestamp}] ${message}`]);
  }, []);

  useEffect(() => {
    // Check browser support
    if (!('showDirectoryPicker' in window)) {
      setBrowserSupported(false);
      addToLog('❌ File System Access API not supported in this browser');
      addToLog('💡 Please use Chrome or Edge for real file downloads');
    }

    // Get dataset configuration
    const datasetConfig = realDatasetDownloader.getConfig();
    setConfig(datasetConfig);

    // Set up callbacks for progress tracking
    realDatasetDownloader.setProgressCallback((progress) => {
      setProgress(progress);
    });
    
    realDatasetDownloader.setLogCallback((message) => {
      addToLog(message);
    });

    addToLog('🎵 Real Open-Source Dataset Downloader Ready');
    addToLog('📊 Target: 10GB of legal, open-source audio data');
    addToLog('🎯 Sources: NSynth, FSD50k, Lakh MIDI, Free Construction Kits');
    addToLog('📁 You will be asked to select a folder ONCE at the beginning');
    addToLog('📂 All files will be automatically organized by producer style');
  }, [addToLog]);

  const handleStartRealDatasetDownload = useCallback(async () => {
    if (isDownloading) return;
    
    setIsDownloading(true);
    addToLog('🚀 Starting REAL open-source dataset download...');
    addToLog('🔐 You will be asked to select a folder ONCE at the beginning...');
    addToLog('📂 All files will be automatically organized after that');
    
    try {
      await realDatasetDownloader.startRealDatasetDownload();
      addToLog('✅ REAL open-source dataset download completed successfully!');
      addToLog('💾 Files are now ACTUALLY saved on your MacBook!');
      addToLog('📊 Check your MacBook storage - it should have increased!');
      
      // Get final stats
      const stats = realDatasetDownloader.getDownloadStats();
      setDownloadStats(stats);
      
    } catch (error: any) {
      addToLog(`❌ Download failed: ${error.message}`);
    } finally {
      setIsDownloading(false);
    }
  }, [isDownloading, addToLog]);

  const handleShowStats = useCallback(() => {
    if (progress) {
      const stats = realDatasetDownloader.getDownloadStats();
      setDownloadStats(stats);
      addToLog('📊 Download statistics updated');
    }
  }, [progress, addToLog]);

  const handleClearLogs = useCallback(() => {
    setLogs([]);
    addToLog('🧹 Logs cleared');
  }, [addToLog]);

  if (!browserSupported) {
    return (
      <div className="real-dataset-download">
        <div className="browser-warning">
          <h2>🚫 Browser Not Supported</h2>
          <p>This feature requires a browser that supports the File System Access API.</p>
          <p>Please use one of the following browsers:</p>
          <ul>
            <li>Google Chrome (recommended)</li>
            <li>Microsoft Edge</li>
            <li>Opera</li>
          </ul>
          <p>Unfortunately, Safari and Firefox do not currently support this feature.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="real-dataset-download">
      <div className="download-header">
        <h2>🎵 Real Open-Source Dataset Downloader</h2>
        <p>Download ACTUAL audio files from legitimate open-source datasets to your MacBook storage!</p>
        <div className="warning-banner">
          ⚠️ <strong>Real Open-Source Download:</strong> This downloads actual audio files from legal, open-source datasets. You'll pick a folder ONCE, then all files are automatically organized by producer style.
        </div>
      </div>

      {/* Dataset Overview */}
      {config && (
        <div className="dataset-overview">
          <h3>📊 10GB Open-Source Dataset Overview</h3>
          <div className="overview-grid">
            <div className="overview-item">
              <div className="overview-value">{config.targetSizeGB}GB</div>
              <div className="overview-label">Target Size</div>
            </div>
            <div className="overview-item">
              <div className="overview-value">{config.sources.length}</div>
              <div className="overview-label">Data Sources</div>
            </div>
            <div className="overview-item">
              <div className="overview-value">{config.producers.length}</div>
              <div className="overview-label">Producer Styles</div>
            </div>
            <div className="overview-item">
              <div className="overview-value">100%</div>
              <div className="overview-label">Legal & Free</div>
            </div>
          </div>
        </div>
      )}

      {/* Data Sources */}
      <div className="download-sources">
        <h3>🎵 Open-Source Audio Sources</h3>
        <div className="sources-grid">
          {config?.sources.map((source, index) => (
            <div key={index} className="source-card">
              <div className="source-icon">🎵</div>
              <h4>{source.name}</h4>
              <p>{source.description}</p>
              <div className="source-license">{source.license}</div>
              <div className="source-size">{source.sizeGB}GB</div>
            </div>
          ))}
        </div>
      </div>

      {/* Producer Styles */}
      <div className="producer-styles">
        <h3>🎯 Producer Styles (Pseudo-Producers)</h3>
        <div className="producers-grid">
          {config?.producers.map((producer, index) => (
            <div key={index} className="producer-card">
              <div className="producer-name">{producer.name}</div>
              <div className="producer-style">{producer.style}</div>
              <div className="producer-description">{producer.description}</div>
              <div className="producer-files">{producer.targetFiles} files</div>
            </div>
          ))}
        </div>
      </div>

      {/* Download Controls */}
      <div className="download-controls">
        <h3>🚀 Download Controls</h3>
        <div className="controls-grid">
          <button 
            onClick={handleStartRealDatasetDownload}
            disabled={isDownloading}
            className="download-button"
          >
            {isDownloading ? '🔄 Downloading...' : '🎵 Start Real Dataset Download'}
          </button>
          
          <button 
            onClick={handleShowStats}
            disabled={!progress}
            className="stats-button"
          >
            📊 Show Stats
          </button>
          
          <button 
            onClick={handleClearLogs}
            className="clear-button"
          >
            🧹 Clear Logs
          </button>
        </div>
      </div>

      {/* Download Progress */}
      {progress && (
        <div className="download-progress">
          <h3>📈 Download Progress</h3>
          <div className="progress-info">
            <div className="progress-item">
              <span className="progress-label">Status:</span>
              <span className="progress-value">{progress.status}</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Current Source:</span>
              <span className="progress-value">{progress.currentSource}</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Files Downloaded:</span>
              <span className="progress-value">{progress.filesDownloaded}</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Total Files:</span>
              <span className="progress-value">{progress.totalFiles}</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Size Downloaded:</span>
              <span className="progress-value">{(progress.bytesDownloaded / (1024 * 1024)).toFixed(2)} MB</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Current File:</span>
              <span className="progress-value">{progress.currentFile}</span>
            </div>
          </div>
          
          {progress.totalFiles > 0 && (
            <div className="progress-bar">
              <div 
                className="progress-fill" 
                style={{ width: `${(progress.filesDownloaded / progress.totalFiles) * 100}%` }}
              ></div>
            </div>
          )}
        </div>
      )}

      {/* Download Stats */}
      {downloadStats && (
        <div className="download-stats">
          <h3>📊 Download Statistics</h3>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-value">{downloadStats.totalFiles}</div>
              <div className="stat-label">Files Downloaded</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{downloadStats.totalSizeMB} MB</div>
              <div className="stat-label">Total Size</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{downloadStats.totalSizeGB} GB</div>
              <div className="stat-label">Size in GB</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{downloadStats.savedFiles}</div>
              <div className="stat-label">Files Saved</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{downloadStats.errors}</div>
              <div className="stat-label">Errors</div>
            </div>
          </div>
        </div>
      )}

      {/* Download Log */}
      <div className="download-log">
        <h3>📝 Download Log</h3>
        <div className="log-content">
          {logs.map((log, index) => (
            <div key={index} className="log-entry">{log}</div>
          ))}
        </div>
      </div>

      {/* Legal Notice */}
      <div className="legal-notice">
        <h3>⚖️ Legal Notice</h3>
        <div className="notice-content">
          <p><strong>All downloads are from legal, open-source datasets:</strong></p>
          <ul>
            <li><strong>NSynth:</strong> Creative Commons licensed musical notes</li>
            <li><strong>FSD50k:</strong> Creative Commons licensed audio clips</li>
            <li><strong>Lakh MIDI:</strong> Creative Commons licensed MIDI files</li>
            <li><strong>Free Construction Kits:</strong> Publicly available free kits</li>
          </ul>
          <p><em>No copyrighted material is downloaded. All content is legally available for use in AI training and music production.</em></p>
        </div>
      </div>
    </div>
  );
};
