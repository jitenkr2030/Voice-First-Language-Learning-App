/**
 * Waveform component for audio visualization
 */

import React, { useEffect, useRef, useState } from 'react';
import './Waveform.css';

export const Waveform = ({
  audioLevel = 0,
  audioBlob = null,
  isRecording = false,
  currentTime = 0,
  duration = 0,
  width = 600,
  height = 100,
  className = ''
}) => {
  const canvasRef = useRef(null);
  const animationRef = useRef(null);
  const [waveformData, setWaveformData] = useState([]);

  // Generate waveform data from audio blob
  useEffect(() => {
    if (audioBlob && !isRecording) {
      generateWaveformFromBlob(audioBlob);
    } else if (isRecording) {
      // Generate live waveform data
      setWaveformData(generateLiveWaveform());
    }
  }, [audioBlob, isRecording]);

  // Animation loop for live recording
  useEffect(() => {
    if (isRecording) {
      const animate = () => {
        setWaveformData(generateLiveWaveform());
        animationRef.current = requestAnimationFrame(animate);
      };
      animate();
    } else {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    }

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [isRecording, audioLevel]);

  // Draw waveform on canvas
  useEffect(() => {
    drawWaveform();
  }, [waveformData, currentTime, duration, width, height]);

  const generateWaveformFromBlob = async (blob) => {
    try {
      // In a real implementation, you would use Web Audio API
      // to analyze the audio and generate waveform data
      const arrayBuffer = await blob.arrayBuffer();
      const audioContext = new AudioContext();
      const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
      
      // Generate waveform data from audio buffer
      const samples = audioBuffer.getChannelData(0);
      const blockSize = Math.floor(samples.length / 100); // 100 data points
      const filteredData = [];
      
      for (let i = 0; i < 100; i++) {
        const start = i * blockSize;
        const end = start + blockSize;
        let sum = 0;
        
        for (let j = start; j < end; j++) {
          sum += Math.abs(samples[j]);
        }
        
        filteredData.push(sum / blockSize);
      }
      
      setWaveformData(filteredData);
    } catch (error) {
      console.error('Error generating waveform:', error);
      // Fallback to random data
      setWaveformData(generateMockWaveform());
    }
  };

  const generateLiveWaveform = () => {
    const dataPoints = 100;
    const newData = [];
    
    for (let i = 0; i < dataPoints; i++) {
      // Create varying amplitude based on audio level and some randomness
      const baseLevel = audioLevel * 0.8;
      const variation = Math.random() * 0.4;
      const normalizedLevel = Math.min((baseLevel + variation), 1);
      newData.push(normalizedLevel);
    }
    
    return newData;
  };

  const generateMockWaveform = () => {
    const dataPoints = 100;
    const newData = [];
    
    for (let i = 0; i < dataPoints; i++) {
      // Generate smooth wave pattern
      const x = (i / dataPoints) * Math.PI * 4;
      const baseWave = (Math.sin(x) + 1) / 2;
      const noise = Math.random() * 0.3;
      newData.push(baseWave + noise);
    }
    
    return newData;
  };

  const drawWaveform = () => {
    const canvas = canvasRef.current;
    if (!canvas || waveformData.length === 0) return;

    const ctx = canvas.getContext('2d');
    const centerY = height / 2;
    const barWidth = width / waveformData.length;
    
    // Clear canvas
    ctx.clearRect(0, 0, width, height);
    
    // Calculate progress position
    const progressPosition = duration > 0 ? (currentTime / duration) * width : 0;
    
    waveformData.forEach((amplitude, index) => {
      const x = index * barWidth;
      const barHeight = amplitude * (height * 0.8);
      
      // Determine color based on recording state and progress
      let color;
      if (isRecording) {
        color = '#ef4444'; // Red for recording
      } else if (x <= progressPosition) {
        color = '#10b981'; // Green for played portion
      } else {
        color = '#6b7280'; // Gray for unplayed portion
      }
      
      // Draw bar
      ctx.fillStyle = color;
      ctx.fillRect(x, centerY - barHeight / 2, barWidth - 1, barHeight);
    });
    
    // Draw progress line
    if (progressPosition > 0 && !isRecording) {
      ctx.strokeStyle = '#f59e0b';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(progressPosition, 0);
      ctx.lineTo(progressPosition, height);
      ctx.stroke();
    }
    
    // Draw center line
    ctx.strokeStyle = '#e5e7eb';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, centerY);
    ctx.lineTo(width, centerY);
    ctx.stroke();
  };

  const handleCanvasClick = (event) => {
    if (!audioBlob || duration === 0 || isRecording) return;
    
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const clickX = event.clientX - rect.left;
    const clickTime = (clickX / width) * duration;
    
    // Emit event to parent component
    // In a real implementation, you would trigger audio seeking
    console.log('Seek to:', clickTime);
  };

  return (
    <div className={`waveform ${className}`}>
      <canvas
        ref={canvasRef}
        width={width}
        height={height}
        onClick={handleCanvasClick}
        className="waveform__canvas"
      />
      
      {/* Time display */}
      <div className="waveform__time-display">
        <span className="waveform__current-time">
          {formatTime(currentTime)}
        </span>
        <span className="waveform__duration">
          {formatTime(duration)}
        </span>
      </div>
      
      {/* Recording indicator */}
      {isRecording && (
        <div className="waveform__recording-indicator">
          <div className="waveform__pulse"></div>
          <span>Recording...</span>
        </div>
      )}
    </div>
  );
};

const formatTime = (seconds) => {
  if (seconds === 0) return '0:00';
  
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = Math.floor(seconds % 60);
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
};

export default Waveform;