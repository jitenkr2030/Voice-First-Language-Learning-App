/**
 * Custom hook for audio analysis functionality
 */

import { useState, useCallback } from 'react';

export const useAudioAnalysis = () => {
  const [analysis, setAnalysis] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState(null);

  const analyzeAudio = useCallback(async (audioBlob) => {
    setIsAnalyzing(true);
    setError(null);
    
    try {
      // Create form data for API request
      const formData = new FormData();
      formData.append('audio', audioBlob, 'recording.webm');
      
      // Send to backend for analysis
      const response = await fetch('/api/speech/analyze', {
        method: 'POST',
        body: formData,
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });
      
      if (!response.ok) {
        throw new Error(`Analysis failed: ${response.statusText}`);
      }
      
      const result = await response.json();
      
      // Process and format the analysis results
      const processedAnalysis = {
        transcription: result.transcription,
        pronunciationScore: Math.round(result.pronunciation_score?.overall || 0),
        fluencyScore: Math.round(result.fluency_score || 0),
        wordsPerMinute: Math.round(result.words_per_minute || 0),
        confidence: Math.round(result.confidence * 100 || 0),
        feedback: result.feedback?.overall_feedback || 'No feedback available',
        improvements: result.feedback?.areas_for_improvement || [],
        wordAnalysis: result.word_analysis || [],
        phonetics: result.phonetic_analysis || {},
        timing: result.timing_analysis || {}
      };
      
      setAnalysis(processedAnalysis);
      return processedAnalysis;
      
    } catch (err) {
      const errorMessage = `Audio analysis failed: ${err.message}`;
      setError(errorMessage);
      console.error('Audio analysis error:', err);
      throw err;
    } finally {
      setIsAnalyzing(false);
    }
  }, []);

  const analyzePronunciation = useCallback(async (audioBlob, referenceText) => {
    setIsAnalyzing(true);
    setError(null);
    
    try {
      const formData = new FormData();
      formData.append('audio', audioBlob, 'recording.webm');
      formData.append('reference_text', referenceText);
      
      const response = await fetch('/api/speech/pronunciation', {
        method: 'POST',
        body: formData,
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });
      
      if (!response.ok) {
        throw new Error(`Pronunciation analysis failed: ${response.statusText}`);
      }
      
      const result = await response.json();
      
      return {
        ...result,
        timestamp: Date.now()
      };
      
    } catch (err) {
      const errorMessage = `Pronunciation analysis failed: ${err.message}`;
      setError(errorMessage);
      console.error('Pronunciation analysis error:', err);
      throw err;
    } finally {
      setIsAnalyzing(false);
    }
  }, []);

  const analyzeFluency = useCallback(async (audioBlob, referenceText = null) => {
    setIsAnalyzing(true);
    setError(null);
    
    try {
      const formData = new FormData();
      formData.append('audio', audioBlob, 'recording.webm');
      if (referenceText) {
        formData.append('reference_text', referenceText);
      }
      
      const response = await fetch('/api/speech/fluency', {
        method: 'POST',
        body: formData,
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });
      
      if (!response.ok) {
        throw new Error(`Fluency analysis failed: ${response.statusText}`);
      }
      
      const result = await response.json();
      
      return {
        ...result,
        timestamp: Date.now()
      };
      
    } catch (err) {
      const errorMessage = `Fluency analysis failed: ${err.message}`;
      setError(errorMessage);
      console.error('Fluency analysis error:', err);
      throw err;
    } finally {
      setIsAnalyzing(false);
    }
  }, []);

  const transcribeAudio = useCallback(async (audioBlob, language = 'en') => {
    setIsAnalyzing(true);
    setError(null);
    
    try {
      const formData = new FormData();
      formData.append('audio_file', audioBlob, 'recording.webm');
      formData.append('language', language);
      
      const response = await fetch('/api/speech/transcribe', {
        method: 'POST',
        body: formData,
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });
      
      if (!response.ok) {
        throw new Error(`Transcription failed: ${response.statusText}`);
      }
      
      const result = await response.json();
      
      return {
        transcription: result.transcription,
        confidence: result.confidence,
        language: result.language,
        duration: result.duration,
        timestamp: Date.now()
      };
      
    } catch (err) {
      const errorMessage = `Transcription failed: ${err.message}`;
      setError(errorMessage);
      console.error('Transcription error:', err);
      throw err;
    } finally {
      setIsAnalyzing(false);
    }
  }, []);

  const comparePronunciations = useCallback(async (audioBlob1, audioBlob2, referenceText = null) => {
    setIsAnalyzing(true);
    setError(null);
    
    try {
      const formData = new FormData();
      formData.append('audio_file1', audioBlob1, 'recording1.webm');
      formData.append('audio_file2', audioBlob2, 'recording2.webm');
      if (referenceText) {
        formData.append('reference_text', referenceText);
      }
      
      const response = await fetch('/api/speech/compare', {
        method: 'POST',
        body: formData,
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });
      
      if (!response.ok) {
        throw new Error(`Comparison failed: ${response.statusText}`);
      }
      
      const result = await response.json();
      
      return {
        ...result,
        timestamp: Date.now()
      };
      
    } catch (err) {
      const errorMessage = `Pronunciation comparison failed: ${err.message}`;
      setError(errorMessage);
      console.error('Comparison error:', err);
      throw err;
    } finally {
      setIsAnalyzing(false);
    }
  }, []);

  const getAnalysisHistory = useCallback(async (limit = 20, offset = 0, exerciseType = null) => {
    try {
      const params = new URLSearchParams({
        limit: limit.toString(),
        offset: offset.toString()
      });
      
      if (exerciseType) {
        params.append('exercise_type', exerciseType);
      }
      
      const response = await fetch(`/api/speech/history?${params}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });
      
      if (!response.ok) {
        throw new Error(`Failed to fetch history: ${response.statusText}`);
      }
      
      const result = await response.json();
      
      return result;
      
    } catch (err) {
      const errorMessage = `Failed to fetch analysis history: ${err.message}`;
      setError(errorMessage);
      console.error('History fetch error:', err);
      throw err;
    }
  }, []);

  const getSpeechStatistics = useCallback(async (timeRange = '30d') => {
    try {
      const response = await fetch(`/api/speech/statistics?time_range=${timeRange}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });
      
      if (!response.ok) {
        throw new Error(`Failed to fetch statistics: ${response.statusText}`);
      }
      
      const result = await response.json();
      
      return result;
      
    } catch (err) {
      const errorMessage = `Failed to fetch speech statistics: ${err.message}`;
      setError(errorMessage);
      console.error('Statistics fetch error:', err);
      throw err;
    }
  }, []);

  const clearAnalysis = useCallback(() => {
    setAnalysis(null);
    setError(null);
  }, []);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    analysis,
    isAnalyzing,
    error,
    analyzeAudio,
    analyzePronunciation,
    analyzeFluency,
    transcribeAudio,
    comparePronunciations,
    getAnalysisHistory,
    getSpeechStatistics,
    clearAnalysis,
    clearError
  };
};