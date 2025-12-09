/**
 * AudioControls component for audio playback control
 */

import React, { useState, useEffect } from 'react';
import { Play, Pause, Volume2, VolumeX, SkipBack, SkipForward } from 'lucide-react';
import { Button } from '../ui/Button';
import './AudioControls.css';

export const AudioControls = ({
  audioRef,
  audioBlob,
  isPlaying,
  currentTime,
  duration,
  onTimeUpdate,
  onPlayPause,
  className = ''
}) => {
  const [volume, setVolume] = useState(1);
  const [isMuted, setIsMuted] = useState(false);
  const [previousVolume, setPreviousVolume] = useState(1);

  // Sync with audio element
  useEffect(() => {
    if (audioRef.current) {
      const audio = audioRef.current;
      
      const handleTimeUpdate = () => {
        if (onTimeUpdate) {
          onTimeUpdate(audio.currentTime);
        }
      };
      
      audio.addEventListener('timeupdate', handleTimeUpdate);
      
      return () => {
        audio.removeEventListener('timeupdate', handleTimeUpdate);
      };
    }
  }, [audioRef, onTimeUpdate]);

  const handlePlayPause = () => {
    if (onPlayPause) {
      onPlayPause();
    }
  };

  const handleSeek = (event) => {
    if (!audioRef.current || duration === 0) return;
    
    const audio = audioRef.current;
    const rect = event.currentTarget.getBoundingClientRect();
    const clickX = event.clientX - rect.left;
    const percentage = clickX / rect.width;
    const newTime = percentage * duration;
    
    audio.currentTime = newTime;
  };

  const handleVolumeChange = (event) => {
    const newVolume = parseFloat(event.target.value);
    setVolume(newVolume);
    
    if (audioRef.current) {
      audioRef.current.volume = newVolume;
    }
    
    if (newVolume === 0) {
      setIsMuted(true);
    } else {
      setIsMuted(false);
    }
  };

  const handleMuteToggle = () => {
    if (!audioRef.current) return;
    
    if (isMuted) {
      // Unmute
      setIsMuted(false);
      setVolume(previousVolume);
      audioRef.current.volume = previousVolume;
    } else {
      // Mute
      setIsMuted(true);
      setPreviousVolume(volume);
      setVolume(0);
      audioRef.current.volume = 0;
    }
  };

  const handleSkipBackward = () => {
    if (!audioRef.current) return;
    audioRef.current.currentTime = Math.max(0, audioRef.current.currentTime - 10);
  };

  const handleSkipForward = () => {
    if (!audioRef.current) return;
    audioRef.current.currentTime = Math.min(duration, audioRef.current.currentTime + 10);
  };

  const formatTime = (time) => {
    if (isNaN(time)) return '0:00';
    
    const minutes = Math.floor(time / 60);
    const seconds = Math.floor(time % 60);
    return `${minutes}:${seconds.toString().padStart(2, '0')}`;
  };

  const progressPercentage = duration > 0 ? (currentTime / duration) * 100 : 0;

  return (
    <div className={`audio-controls ${className}`}>
      {/* Progress Bar */}
      <div className="audio-controls__progress-container">
        <div 
          className="audio-controls__progress-bar"
          onClick={handleSeek}
        >
          <div 
            className="audio-controls__progress-fill"
            style={{ width: `${progressPercentage}%` }}
          />
          <div 
            className="audio-controls__progress-handle"
            style={{ left: `${progressPercentage}%` }}
          />
        </div>
        
        <div className="audio-controls__time-display">
          <span className="audio-controls__current-time">
            {formatTime(currentTime)}
          </span>
          <span className="audio-controls__duration">
            {formatTime(duration)}
          </span>
        </div>
      </div>

      {/* Main Controls */}
      <div className="audio-controls__main">
        <Button
          variant="ghost"
          size="sm"
          onClick={handleSkipBackward}
          className="audio-controls__skip-btn"
          title="Skip backward 10s"
        >
          <SkipBack className="icon" />
        </Button>

        <Button
          variant="primary"
          size="lg"
          onClick={handlePlayPause}
          className="audio-controls__play-btn"
          title={isPlaying ? 'Pause' : 'Play'}
        >
          {isPlaying ? (
            <Pause className="icon" />
          ) : (
            <Play className="icon" />
          )}
        </Button>

        <Button
          variant="ghost"
          size="sm"
          onClick={handleSkipForward}
          className="audio-controls__skip-btn"
          title="Skip forward 10s"
        >
          <SkipForward className="icon" />
        </Button>
      </div>

      {/* Volume Control */}
      <div className="audio-controls__volume">
        <Button
          variant="ghost"
          size="sm"
          onClick={handleMuteToggle}
          className="audio-controls__mute-btn"
          title={isMuted ? 'Unmute' : 'Mute'}
        >
          {isMuted || volume === 0 ? (
            <VolumeX className="icon" />
          ) : (
            <Volume2 className="icon" />
          )}
        </Button>
        
        <div className="audio-controls__volume-slider">
          <input
            type="range"
            min="0"
            max="1"
            step="0.1"
            value={volume}
            onChange={handleVolumeChange}
            className="audio-controls__volume-range"
          />
        </div>
        
        <span className="audio-controls__volume-label">
          {Math.round(volume * 100)}%
        </span>
      </div>
    </div>
  );
};

export default AudioControls;