/**
 * AudioRecorder component for voice recording functionality
 * Handles recording, playback, and real-time audio analysis
 */

import React, { useState, useRef, useEffect } from 'react';
import { Button } from './ui/Button';
import { Waveform } from './audio/Waveform';
import { AudioControls } from './audio/AudioControls';
import { useRecording } from '../../hooks/useRecording';
import { useAudioAnalysis } from '../../hooks/useAudioAnalysis';
import { Mic, MicOff, Play, Pause, Square } from 'lucide-react';
import './AudioRecorder.css';

export const AudioRecorder = ({
  onRecordingComplete,
  onAnalysisComplete,
  maxDuration = 300, // 5 minutes
  showWaveform = true,
  showControls = true,
  className = ''
}) => {
  const [isRecording, setIsRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [duration, setDuration] = useState(0);
  const [currentTime, setCurrentTime] = useState(0);

  const {
    startRecording,
    stopRecording,
    pauseRecording,
    resumeRecording,
    getRecordingBlob,
    audioLevel
  } = useRecording();

  const {
    analyzeAudio,
    analysis,
    isAnalyzing,
    error
  } = useAudioAnalysis();

  const audioRef = useRef(null);
  const timerRef = useRef(null);

  // Timer effect
  useEffect(() => {
    if (isRecording) {
      timerRef.current = setInterval(() => {
        setDuration(prev => {
          if (prev >= maxDuration) {
            handleStopRecording();
            return prev;
          }
          return prev + 1;
        });
      }, 1000);
    } else {
      if (timerRef.current) {
        clearInterval(timerRef.current);
        timerRef.current = null;
      }
    }

    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    };
  }, [isRecording, maxDuration]);

  // Audio playback effect
  useEffect(() => {
    if (audioRef.current) {
      const audio = audioRef.current;
      
      const updateTime = () => setCurrentTime(audio.currentTime);
      const handleEnded = () => setIsPlaying(false);
      
      audio.addEventListener('timeupdate', updateTime);
      audio.addEventListener('ended', handleEnded);
      
      return () => {
        audio.removeEventListener('timeupdate', updateTime);
        audio.removeEventListener('ended', handleEnded);
      };
    }
  }, [audioBlob]);

  const handleStartRecording = async () => {
    try {
      await startRecording();
      setIsRecording(true);
      setDuration(0);
      setCurrentTime(0);
      setAudioBlob(null);
    } catch (error) {
      console.error('Failed to start recording:', error);
      // Handle microphone permission error
    }
  };

  const handleStopRecording = async () => {
    try {
      const blob = await stopRecording();
      setIsRecording(false);
      setAudioBlob(blob);
      
      // Auto-analyze if callback provided
      if (onRecordingComplete) {
        onRecordingComplete(blob);
      }
    } catch (error) {
      console.error('Failed to stop recording:', error);
    }
  };

  const handlePauseRecording = async () => {
    try {
      await pauseRecording();
      setIsRecording(false);
    } catch (error) {
      console.error('Failed to pause recording:', error);
    }
  };

  const handleResumeRecording = async () => {
    try {
      await resumeRecording();
      setIsRecording(true);
    } catch (error) {
      console.error('Failed to resume recording:', error);
    }
  };

  const handlePlayPause = () => {
    if (!audioRef.current || !audioBlob) return;

    if (isPlaying) {
      audioRef.current.pause();
      setIsPlaying(false);
    } else {
      audioRef.current.play();
      setIsPlaying(true);
    }
  };

  const handleAnalyzeAudio = async () => {
    if (!audioBlob) return;

    try {
      const result = await analyzeAudio(audioBlob);
      if (onAnalysisComplete) {
        onAnalysisComplete(result);
      }
    } catch (error) {
      console.error('Audio analysis failed:', error);
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const progressPercentage = audioBlob ? (currentTime / duration) * 100 : 0;

  return (
    <div className={`audio-recorder ${className}`}>
      {/* Recording Controls */}
      <div className="recording-controls">
        <div className="record-button-container">
          {!isRecording && !audioBlob && (
            <Button
              onClick={handleStartRecording}
              variant="primary"
              size="lg"
              className="record-button"
            >
              <Mic className="icon" />
              Start Recording
            </Button>
          )}

          {isRecording && (
            <div className="recording-active">
              <Button
                onClick={handlePauseRecording}
                variant="warning"
                size="lg"
                className="record-button"
              >
                <Pause className="icon" />
                Pause
              </Button>
              
              <Button
                onClick={handleStopRecording}
                variant="danger"
                size="lg"
                className="record-button"
              >
                <Square className="icon" />
                Stop
              </Button>
            </div>
          )}

          {audioBlob && !isRecording && (
            <div className="playback-controls">
              <Button
                onClick={handlePlayPause}
                variant="primary"
                size="lg"
                className="record-button"
              >
                {isPlaying ? <Pause className="icon" /> : <Play className="icon" />}
                {isPlaying ? 'Pause' : 'Play'}
              </Button>

              <Button
                onClick={handleStartRecording}
                variant="secondary"
                size="lg"
                className="record-button"
              >
                <Mic className="icon" />
                Record Again
              </Button>

              <Button
                onClick={handleAnalyzeAudio}
                variant="success"
                size="lg"
                className="record-button"
                disabled={isAnalyzing}
              >
                {isAnalyzing ? 'Analyzing...' : 'Analyze Speech'}
              </Button>
            </div>
          )}
        </div>

        {/* Recording Status */}
        {isRecording && (
          <div className="recording-status">
            <div className="recording-indicator">
              <div className="pulse"></div>
              <span>Recording... {formatTime(duration)}</span>
            </div>
          </div>
        )}

        {/* Duration Display */}
        {audioBlob && (
          <div className="duration-display">
            Duration: {formatTime(duration)}
          </div>
        )}
      </div>

      {/* Waveform Visualization */}
      {showWaveform && (isRecording || audioBlob) && (
        <div className="waveform-container">
          <Waveform
            audioLevel={audioLevel}
            audioBlob={audioBlob}
            isRecording={isRecording}
            currentTime={currentTime}
            duration={duration}
          />
        </div>
      )}

      {/* Audio Controls */}
      {showControls && audioBlob && (
        <AudioControls
          audioRef={audioRef}
          audioBlob={audioBlob}
          isPlaying={isPlaying}
          currentTime={currentTime}
          duration={duration}
          onTimeUpdate={setCurrentTime}
          onPlayPause={handlePlayPause}
        />
      )}

      {/* Hidden Audio Element */}
      {audioBlob && (
        <audio
          ref={audioRef}
          src={URL.createObjectURL(audioBlob)}
          style={{ display: 'none' }}
        />
      )}

      {/* Analysis Results */}
      {analysis && (
        <div className="analysis-results">
          <h3>Speech Analysis</h3>
          <div className="analysis-grid">
            <div className="analysis-item">
              <label>Pronunciation Score</label>
              <div className="score">{analysis.pronunciationScore}%</div>
            </div>
            <div className="analysis-item">
              <label>Fluency Score</label>
              <div className="score">{analysis.fluencyScore}%</div>
            </div>
            <div className="analysis-item">
              <label>Words Per Minute</label>
              <div className="score">{analysis.wordsPerMinute}</div>
            </div>
            <div className="analysis-item">
              <label>Confidence</label>
              <div className="score">{analysis.confidence}%</div>
            </div>
          </div>
          
          {analysis.feedback && (
            <div className="feedback-section">
              <h4>Feedback</h4>
              <p>{analysis.feedback}</p>
            </div>
          )}
          
          {analysis.improvements && analysis.improvements.length > 0 && (
            <div className="improvements-section">
              <h4>Areas for Improvement</h4>
              <ul>
                {analysis.improvements.map((improvement, index) => (
                  <li key={index}>{improvement}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Error Display */}
      {error && (
        <div className="error-display">
          <p>Error: {error}</p>
        </div>
      )}
    </div>
  );
};

export default AudioRecorder;