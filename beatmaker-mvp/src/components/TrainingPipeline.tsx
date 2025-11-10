import React, { useState, useEffect } from 'react';

interface TrainingSummary {
  dataset_info: {
    total_files: number;
    producers: string[];
    stem_types: string[];
    training_samples: number;
    validation_samples: number;
  };
  producer_distribution: Record<string, number>;
  stem_type_distribution: Record<string, number>;
  bpm_distribution: {
    min: number;
    max: number;
    mean: number;
  };
  key_distribution: Record<string, number>;
}

interface ArrangementTemplate {
  structure: string[];
  typical_length: number;
  intro_length: number;
  verse_length: number;
  hook_length: number;
  bridge_length?: number;
  outro_length: number;
  style_notes: string;
}

interface ProducerStyleProfile {
  avg_bpm: number;
  avg_duration: number;
  stem_distribution: Record<string, number>;
  key_distribution: Record<string, number>;
  total_files: number;
}

const TrainingPipeline: React.FC = () => {
  const [trainingSummary, setTrainingSummary] = useState<TrainingSummary | null>(null);
  const [arrangementTemplates, setArrangementTemplates] = useState<Record<string, ArrangementTemplate> | null>(null);
  const [producerProfiles, setProducerProfiles] = useState<Record<string, ProducerStyleProfile> | null>(null);
  const [generatedStems, setGeneratedStems] = useState<string[]>([]);
  const [generatedInstrumentals, setGeneratedInstrumentals] = useState<string[]>([]);
  const [aiGeneratedSamples, setAiGeneratedSamples] = useState<string[]>([]);
  const [trainingProgress, setTrainingProgress] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadTrainingData();
  }, []);

  const loadTrainingData = async () => {
    try {
      // Load training summary
      const summaryResponse = await fetch('/training_output/training_summary.json');
      if (summaryResponse.ok) {
        const summary = await summaryResponse.json();
        setTrainingSummary(summary);
      }

      // Load arrangement templates
      const templatesResponse = await fetch('/training_output/arrangement_templates.json');
      if (templatesResponse.ok) {
        const templates = await templatesResponse.json();
        setArrangementTemplates(templates);
      }

      // Load producer profiles
      const profilesResponse = await fetch('/training_output/producer_style_profiles.json');
      if (profilesResponse.ok) {
        const profiles = await profilesResponse.json();
        setProducerProfiles(profiles);
      }

      // Load generated stems list
      const stemsResponse = await fetch('/training_output/generated_stems/');
      if (stemsResponse.ok) {
        const stemsText = await stemsResponse.text();
        const stemsList = stemsText.split('\n').filter(name => name.endsWith('.wav'));
        setGeneratedStems(stemsList);
      }

      // Load generated instrumentals list
      const instrumentalsResponse = await fetch('/training_output/generated_instrumentals/');
      if (instrumentalsResponse.ok) {
        const instrumentalsText = await instrumentalsResponse.text();
        const instrumentalsList = instrumentalsText.split('\n').filter(name => name.endsWith('.wav'));
        setGeneratedInstrumentals(instrumentalsList);
      }

      // Load AI-generated samples
      const aiSamplesResponse = await fetch('/ai_models/ai_generated_samples/');
      if (aiSamplesResponse.ok) {
        const aiSamplesText = await aiSamplesResponse.text();
        const aiSamplesList = aiSamplesText.split('\n').filter(name => name.endsWith('.wav'));
        setAiGeneratedSamples(aiSamplesList);
      }

      // Load training progress
      const progressResponse = await fetch('/ai_models/training_history.json');
      if (progressResponse.ok) {
        const progress = await progressResponse.json();
        setTrainingProgress(progress);
      }

    } catch (error) {
      console.error('Error loading training data:', error);
    } finally {
      setLoading(false);
    }
  };

  const playAudio = (filename: string, type: 'stems' | 'instrumentals' | 'ai') => {
    let audioPath;
    if (type === 'ai') {
      audioPath = `/ai_models/ai_generated_samples/${filename}`;
    } else {
      audioPath = `/training_output/generated_${type}/${filename}`;
    }
    const audio = new Audio(audioPath);
    audio.play().catch(console.error);
  };

  if (loading) {
    return (
      <div className="training-pipeline">
        <h2>🎵 Producer-AI Training Pipeline</h2>
        <div className="loading">Loading training data...</div>
      </div>
    );
  }

  return (
    <div className="training-pipeline">
      <h2>🎵 Producer-AI Training Pipeline</h2>
      
      {/* Dataset Overview */}
      {trainingSummary && (
        <div className="dataset-overview">
          <h3>📊 Dataset Overview</h3>
          <div className="stats-grid">
            <div className="stat-card">
              <h4>Total Files</h4>
              <div className="stat-value">{trainingSummary.dataset_info.total_files.toLocaleString()}</div>
            </div>
            <div className="stat-card">
              <h4>Producers</h4>
              <div className="stat-value">{trainingSummary.dataset_info.producers.length}</div>
            </div>
            <div className="stat-card">
              <h4>Stem Types</h4>
              <div className="stat-value">{trainingSummary.dataset_info.stem_types.length}</div>
            </div>
            <div className="stat-card">
              <h4>Training Samples</h4>
              <div className="stat-value">{trainingSummary.dataset_info.training_samples.toLocaleString()}</div>
            </div>
          </div>
        </div>
      )}

      {/* Producer Distribution */}
      {trainingSummary && (
        <div className="producer-distribution">
          <h3>👥 Producer Distribution</h3>
          <div className="distribution-chart">
            {Object.entries(trainingSummary.producer_distribution).map(([producer, count]) => (
              <div key={producer} className="producer-bar">
                <div className="producer-name">{producer}</div>
                <div className="producer-count">{count} files</div>
                <div className="producer-bar-fill" style={{ width: `${(count / 800) * 100}%` }}></div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Stem Type Distribution */}
      {trainingSummary && (
        <div className="stem-distribution">
          <h3>🎵 Stem Type Distribution</h3>
          <div className="stem-chart">
            {Object.entries(trainingSummary.stem_type_distribution).map(([stem, count]) => (
              <div key={stem} className="stem-item">
                <div className="stem-name">{stem}</div>
                <div className="stem-count">{count} files</div>
                <div className="stem-bar-fill" style={{ width: `${(count / 2500) * 100}%` }}></div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Arrangement Templates */}
      {arrangementTemplates && (
        <div className="arrangement-templates">
          <h3>🎼 Arrangement Templates</h3>
          <div className="templates-grid">
            {Object.entries(arrangementTemplates).map(([producer, template]) => (
              <div key={producer} className="template-card">
                <h4>{producer}</h4>
                <div className="template-structure">
                  {template.structure.map((section, idx) => (
                    <span key={idx} className="structure-section">{section}</span>
                  ))}
                </div>
                <div className="template-details">
                  <div>Length: {template.typical_length}s</div>
                  <div>Style: {template.style_notes}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* AI Generated Samples */}
      <div className="ai-generated-samples">
        <h3>🤖 AI-Generated Samples (Trained Model)</h3>
        <div className="ai-samples-info">
          <p>These samples were generated by the trained neural network after learning from the producer dataset.</p>
          {trainingProgress && (
            <div className="training-stats">
              <span>Final Training Loss: {trainingProgress.train_losses[trainingProgress.train_losses.length - 1].toFixed(4)}</span>
              <span>Final Validation Loss: {trainingProgress.val_losses[trainingProgress.val_losses.length - 1].toFixed(4)}</span>
              <span>Best Validation Loss: {trainingProgress.best_val_loss.toFixed(4)}</span>
            </div>
          )}
        </div>
        <div className="ai-samples-grid">
          {aiGeneratedSamples.slice(0, 16).map((filename, idx) => (
            <div key={idx} className="ai-sample-item">
              <div className="ai-sample-filename">{filename}</div>
              <button 
                onClick={() => playAudio(filename, 'ai')}
                className="play-button ai-play-button"
              >
                🤖 Play AI
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Generated Stems */}
      <div className="generated-stems">
        <h3>🎹 Generated Stems (Programmatic)</h3>
        <div className="stems-grid">
          {generatedStems.slice(0, 12).map((filename, idx) => (
            <div key={idx} className="stem-item">
              <div className="stem-filename">{filename}</div>
              <button 
                onClick={() => playAudio(filename, 'stems')}
                className="play-button"
              >
                ▶️ Play
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Generated Instrumentals */}
      <div className="generated-instrumentals">
        <h3>🎼 Generated Full Instrumentals</h3>
        <div className="instrumentals-grid">
          {generatedInstrumentals.filter(name => name.includes('mixed')).slice(0, 8).map((filename, idx) => (
            <div key={idx} className="instrumental-item">
              <div className="instrumental-filename">{filename}</div>
              <button 
                onClick={() => playAudio(filename, 'instrumentals')}
                className="play-button"
              >
                ▶️ Play
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Training Statistics */}
      {trainingSummary && (
        <div className="training-stats">
          <h3>📈 Training Statistics</h3>
          <div className="stats-row">
            <div className="stat">
              <span className="stat-label">BPM Range:</span>
              <span className="stat-value">{trainingSummary.bpm_distribution.min} - {trainingSummary.bpm_distribution.max}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Average BPM:</span>
              <span className="stat-value">{trainingSummary.bpm_distribution.mean.toFixed(1)}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Most Common Key:</span>
              <span className="stat-value">{Object.entries(trainingSummary.key_distribution)[0][0]}</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default TrainingPipeline;
