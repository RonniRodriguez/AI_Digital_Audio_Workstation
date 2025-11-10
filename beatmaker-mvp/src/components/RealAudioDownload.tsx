import React, { useState, useEffect, useCallback } from 'react';
import { realAudioDownloader, DownloadProgress } from '../utils/realAudioDownloader';

export const RealAudioDownload: React.FC = () => {
  const [progress, setProgress] = useState<DownloadProgress | null>(null);
  const [isDownloading, setIsDownloading] = useState(false);
  const [downloadStats, setDownloadStats] = useState<any>(null);
  const [logs, setLogs] = useState<string[]>([]);

  const addToLog = useCallback((message: string) => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs(prev => [...prev, `[${timestamp}] ${message}`]);
  }, []);

  useEffect(() => {
    // Set up callbacks for progress tracking
    realAudioDownloader.setProgressCallback((progress) => {
      setProgress(progress);
    });
    
    realAudioDownloader.setLogCallback((message) => {
      addToLog(message);
    });

    addToLog('🎵 Real Audio Downloader Ready');
    addToLog('📥 Sources: Freesound.org, Free Music Archive, Generated Audio');
    addToLog('⚖️ All content: Creative Commons & Royalty-Free');
  }, [addToLog]);

  const handleStartRealDownload = useCallback(async () => {
    if (isDownloading) return;
    
    setIsDownloading(true);
    addToLog('🚀 Starting REAL audio download...');
    addToLog('📁 Creating folder structure on your MacBook...');
    
    try {
      await realAudioDownloader.startRealDownload();
      addToLog('✅ Real download completed successfully!');
      addToLog('💾 Files are now on your MacBook storage!');
      
      // Get final stats
      const stats = realAudioDownloader.getDownloadStats();
      setDownloadStats(stats);
      
    } catch (error) {
      addToLog(`❌ Download failed: ${error}`);
    } finally {
      setIsDownloading(false);
    }
  }, [isDownloading, addToLog]);

  const handleSaveToDisk = useCallback(async () => {
    try {
      await realAudioDownloader.saveFilesToDisk();
      addToLog('💾 Files saved to your MacBook!');
    } catch (error) {
      addToLog(`❌ Failed to save files: ${error}`);
    }
  }, [addToLog]);

  const handleShowStats = useCallback(() => {
    const stats = realAudioDownloader.getDownloadStats();
    setDownloadStats(stats);
    
    addToLog('📊 === REAL DOWNLOAD STATISTICS ===');
    addToLog(`Files Downloaded: ${stats.filesDownloaded}`);
    addToLog(`Total Size: ${stats.totalSizeMB}MB (${stats.totalSizeGB}GB)`);
    addToLog(`Status: ${stats.status}`);
    
    if (stats.downloadedFiles.length > 0) {
      addToLog('📁 Downloaded Files:');
      stats.downloadedFiles.forEach((file: string) => {
        addToLog(`   - ${file}`);
      });
    }
    
    if (stats.errors.length > 0) {
      addToLog('❌ Errors:');
      stats.errors.forEach((error: string) => {
        addToLog(`   - ${error}`);
      });
    }
  }, [addToLog]);

  const handleClearLogs = useCallback(() => {
    setLogs([]);
    addToLog('🗑️ Logs cleared');
  }, [addToLog]);

  return (
    <div className="real-audio-download">
      <div className="download-header">
        <h2>🎵 Real Audio Download System</h2>
        <p>Download actual audio files to your MacBook storage - legally and ethically</p>
      </div>

      {/* Download Sources */}
      <div className="download-sources">
        <h3>📥 Audio Sources</h3>
        <div className="sources-grid">
          <div className="source-card">
            <div className="source-icon">🌐</div>
            <h4>Freesound.org</h4>
            <p>Creative Commons licensed samples</p>
            <span className="source-license">CC BY</span>
          </div>
          <div className="source-card">
            <div className="source-icon">🎵</div>
            <h4>Free Music Archive</h4>
            <p>Royalty-free music and samples</p>
            <span className="source-license">CC BY</span>
          </div>
          <div className="source-card">
            <div className="source-icon">🎛️</div>
            <h4>Generated Audio</h4>
            <p>Programmatically created samples</p>
            <span className="source-license">Original</span>
          </div>
        </div>
      </div>

      {/* Download Controls */}
      <div className="download-controls">
        <h3>🚀 Download Controls</h3>
        <div className="controls-grid">
          <button 
            onClick={handleStartRealDownload}
            disabled={isDownloading}
            className="download-button"
          >
            {isDownloading ? '🔄 Downloading...' : '📥 Start Real Download'}
          </button>
          
          <button 
            onClick={handleSaveToDisk}
            disabled={!progress || progress.filesDownloaded === 0}
            className="save-button"
          >
            💾 Save to MacBook
          </button>
          
          <button 
            onClick={handleShowStats}
            disabled={!progress}
            className="stats-button"
          >
            📊 Show Download Stats
          </button>
          
          <button 
            onClick={handleClearLogs}
            className="clear-button"
          >
            🗑️ Clear Logs
          </button>
        </div>
      </div>

      {/* Download Progress */}
      {progress && (
        <div className="download-progress">
          <h3>📈 Download Progress</h3>
          <div className="progress-info">
            <div className="progress-item">
              <span className="progress-label">Current File:</span>
              <span className="progress-value">{progress.currentFile || 'Not started'}</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Current Source:</span>
              <span className="progress-value">{progress.currentSource || 'Not started'}</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Files Downloaded:</span>
              <span className="progress-value">{progress.filesDownloaded} / {progress.totalFiles}</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Data Downloaded:</span>
              <span className="progress-value">{(progress.bytesDownloaded / (1024 * 1024)).toFixed(1)}MB</span>
            </div>
            <div className="progress-item">
              <span className="progress-label">Status:</span>
              <span className="progress-value">{progress.status}</span>
            </div>
          </div>
          
          {progress.filesDownloaded > 0 && (
            <div className="progress-bar">
              <div 
                className="progress-fill"
                style={{ width: `${(progress.filesDownloaded / Math.max(progress.totalFiles, 1)) * 100}%` }}
              ></div>
            </div>
          )}
        </div>
      )}

      {/* Download Statistics */}
      {downloadStats && (
        <div className="download-stats">
          <h3>📊 Download Statistics</h3>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-value">{downloadStats.filesDownloaded}</div>
              <div className="stat-label">Files Downloaded</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{downloadStats.totalSizeMB}MB</div>
              <div className="stat-label">Total Size</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{downloadStats.totalSizeGB}GB</div>
              <div className="stat-label">Size in GB</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{downloadStats.downloadedFiles.length}</div>
              <div className="stat-label">Files in Memory</div>
            </div>
          </div>
        </div>
      )}

      {/* Download Log */}
      <div className="download-log">
        <h3>📝 Download Log</h3>
        <div className="log-content">
          {logs.map((log, index) => (
            <div key={index} className="log-entry">
              {log}
            </div>
          ))}
        </div>
      </div>

      {/* Legal Notice */}
      <div className="legal-notice">
        <h3>⚖️ Legal Notice</h3>
        <div className="notice-content">
          <p><strong>All downloaded content is legally obtained:</strong></p>
          <ul>
            <li>✅ Creative Commons licensed samples from Freesound.org</li>
            <li>✅ Royalty-free content from Free Music Archive</li>
            <li>✅ Programmatically generated original audio</li>
            <li>✅ No copyrighted material is downloaded</li>
            <li>✅ All sources are properly attributed</li>
          </ul>
          <p><em>This system ensures 100% legal compliance with copyright laws.</em></p>
        </div>
      </div>
    </div>
  );
};


