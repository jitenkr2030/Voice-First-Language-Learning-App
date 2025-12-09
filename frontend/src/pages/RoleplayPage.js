"""
Roleplay Page - AI-powered roleplay practice interface
"""

import React, { useEffect, useState, useRef } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { motion, AnimatePresence } from 'framer-motion';
import { useParams } from 'react-router-dom';
import { 
  Mic, 
  MicOff, 
  Play, 
  Pause, 
  RotateCcw, 
  Volume2, 
  VolumeX,
  Settings,
  MessageCircle,
  Clock,
  Target,
  Award
} from 'lucide-react';
import { 
  selectAvailableScenarios, 
  selectCurrentSession, 
  selectConversation, 
  selectRecording,
  selectRoleplayLoading 
} from '../store/slices/roleplaySlice';
import { 
  generateRoleplay, 
  submitSpeechResponse, 
  resetRoleplay,
  startRecording,
  stopRecording
} from '../store/slices/roleplaySlice';
import ScenarioSelector from '../components/roleplay/ScenarioSelector';
import ConversationView from '../components/roleplay/ConversationView';
import AudioRecorder from '../components/roleplay/AudioRecorder';
import ScoreDisplay from '../components/roleplay/ScoreDisplay';
import FeedbackPanel from '../components/roleplay/FeedbackPanel';
import LoadingSpinner from '../components/common/LoadingSpinner';
import toast from 'react-hot-toast';

const RoleplayPage = () => {
  const dispatch = useDispatch();
  const { scenario: scenarioParam } = useParams();
  
  const availableScenarios = useSelector(selectAvailableScenarios);
  const currentSession = useSelector(selectCurrentSession);
  const conversation = useSelector(selectConversation);
  const recording = useSelector(selectRecording);
  const loading = useSelector(selectRoleplayLoading);
  
  const [selectedScenario, setSelectedScenario] = useState(null);
  const [difficulty, setDifficulty] = useState('intermediate');
  const [showSettings, setShowSettings] = useState(false);
  const [sessionTimer, setSessionTimer] = useState(0);
  const [showFeedback, setShowFeedback] = useState(false);
  
  const timerRef = useRef(null);
  const audioRef = useRef(null);

  useEffect(() => {
    if (scenarioParam) {
      const scenario = availableScenarios.find(s => s.id === scenarioParam);
      if (scenario) {
        setSelectedScenario(scenario);
      }
    }
    
    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    };
  }, [scenarioParam, availableScenarios]);

  useEffect(() => {
    if (conversation.status === 'active' && !timerRef.current) {
      timerRef.current = setInterval(() => {
        setSessionTimer(prev => prev + 1);
      }, 1000);
    } else if (conversation.status !== 'active' && timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }

    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    };
  }, [conversation.status]);

  useEffect(() => {
    if (conversation.score !== null && conversation.feedback) {
      setShowFeedback(true);
    }
  }, [conversation.score, conversation.feedback]);

  const handleStartRoleplay = async () => {
    if (!selectedScenario) {
      toast.error('Please select a scenario first');
      return;
    }

    try {
      await dispatch(generateRoleplay({
        scenario: selectedScenario.id,
        difficulty
      })).unwrap();
      
      setSessionTimer(0);
      toast.success('Roleplay started! Good luck!');
    } catch (error) {
      toast.error('Failed to start roleplay. Please try again.');
    }
  };

  const handleStopRecording = async () => {
    try {
      await dispatch(stopRecording()).unwrap();
      
      if (recording.audioBlob) {
        await dispatch(submitSpeechResponse({
          sessionId: currentSession?.session_id,
          audioBlob: recording.audioBlob,
          userInput: 'Student response'
        })).unwrap();
        
        toast.success('Response recorded and analyzed!');
      }
    } catch (error) {
      toast.error('Failed to process your response. Please try again.');
    }
  };

  const handleReset = () => {
    dispatch(resetRoleplay());
    setSessionTimer(0);
    setShowFeedback(false);
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const canStartRecording = () => {
    return conversation.status === 'active' && 
           !recording.isRecording && 
           conversation.turns.length > 0 &&
           conversation.turns[conversation.turns.length - 1]?.type === 'ai_response';
  };

  const canSubmitResponse = () => {
    return recording.isRecording === false && 
           recording.audioBlob !== null;
  };

  if (loading && !currentSession) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="large" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">AI Roleplay Practice</h1>
              <p className="text-sm text-gray-600">
                Practice real conversations with AI-powered roleplay scenarios
              </p>
            </div>
            <div className="flex items-center space-x-4">
              {conversation.status === 'active' && (
                <div className="flex items-center text-sm text-gray-600">
                  <Clock className="h-4 w-4 mr-1" />
                  {formatTime(sessionTimer)}
                </div>
              )}
              <button
                onClick={() => setShowSettings(!showSettings)}
                className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-md transition-colors"
              >
                <Settings className="h-5 w-5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {!currentSession ? (
          /* Scenario Selection */
          <div className="space-y-6">
            <div className="text-center">
              <h2 className="text-xl font-semibold text-gray-900 mb-2">
                Choose Your Roleplay Scenario
              </h2>
              <p className="text-gray-600">
                Select a scenario to practice and improve your {selectedScenario?.category || 'conversational'} English skills
              </p>
            </div>
            
            <ScenarioSelector
              scenarios={availableScenarios}
              selectedScenario={selectedScenario}
              onScenarioSelect={setSelectedScenario}
              difficulty={difficulty}
              onDifficultyChange={setDifficulty}
            />
            
            {selectedScenario && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="bg-white rounded-lg shadow p-6"
              >
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">
                      {selectedScenario.name}
                    </h3>
                    <p className="text-sm text-gray-600">{selectedScenario.description}</p>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-gray-600">Estimated Time</div>
                    <div className="text-lg font-semibold text-blue-600">
                      {selectedScenario.estimatedTime} min
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4">
                    <div className="flex items-center text-sm text-gray-600">
                      <Target className="h-4 w-4 mr-1" />
                      Difficulty: {difficulty}
                    </div>
                    <div className="flex items-center text-sm text-gray-600">
                      <MessageCircle className="h-4 w-4 mr-1" />
                      {selectedScenario.category}
                    </div>
                  </div>
                  
                  <button
                    onClick={handleStartRoleplay}
                    disabled={loading}
                    className="bg-blue-600 text-white px-6 py-3 rounded-md font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center space-x-2"
                  >
                    {loading ? (
                      <LoadingSpinner size="small" />
                    ) : (
                      <>
                        <Play className="h-4 w-4" />
                        <span>Start Roleplay</span>
                      </>
                    )}
                  </button>
                </div>
              </motion.div>
            )}
          </div>
        ) : (
          /* Active Roleplay Session */
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Main Conversation Area */}
            <div className="lg:col-span-2 space-y-6">
              {/* Conversation View */}
              <div className="bg-white rounded-lg shadow">
                <div className="p-6 border-b">
                  <div className="flex items-center justify-between">
                    <h2 className="text-lg font-semibold text-gray-900">
                      {currentSession?.scenario?.title || 'Roleplay Session'}
                    </h2>
                    <div className="flex items-center space-x-2">
                      {conversation.score !== null && (
                        <div className="flex items-center text-sm text-green-600">
                          <Award className="h-4 w-4 mr-1" />
                          Score: {conversation.score}%
                        </div>
                      )}
                      <button
                        onClick={handleReset}
                        className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-md transition-colors"
                      >
                        <RotateCcw className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                </div>
                
                <ConversationView
                  conversation={conversation}
                  onPlayAudio={(audioUrl) => {
                    if (audioRef.current && audioUrl) {
                      audioRef.current.src = audioUrl;
                      audioRef.current.play();
                    }
                  }}
                />
              </div>

              {/* Audio Recorder */}
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Your Response</h3>
                <AudioRecorder
                  isRecording={recording.isRecording}
                  audioBlob={recording.audioBlob}
                  recordingLevel={recording.level}
                  onStartRecording={() => dispatch(startRecording())}
                  onStopRecording={handleStopRecording}
                  onClearRecording={() => {}}
                  disabled={!canStartRecording() && !canSubmitResponse()}
                />
              </div>
            </div>

            {/* Sidebar */}
            <div className="space-y-6">
              {/* Score Display */}
              {conversation.score !== null && (
                <motion.div
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                >
                  <ScoreDisplay
                    score={conversation.score}
                    analysis={conversation.analysis}
                  />
                </motion.div>
              )}

              {/* Session Controls */}
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Session Controls</h3>
                <div className="space-y-3">
                  <button
                    onClick={handleStartRoleplay}
                    disabled={loading}
                    className="w-full bg-blue-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    Restart Session
                  </button>
                  
                  <button
                    onClick={() => setShowFeedback(!showFeedback)}
                    className="w-full bg-gray-100 text-gray-700 px-4 py-2 rounded-md text-sm font-medium hover:bg-gray-200 transition-colors"
                  >
                    {showFeedback ? 'Hide' : 'Show'} Feedback
                  </button>
                </div>
              </div>

              {/* Scenario Info */}
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Scenario Details</h3>
                <div className="space-y-3 text-sm">
                  <div>
                    <span className="text-gray-600">Type:</span>
                    <span className="ml-2 font-medium">{selectedScenario?.category}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Difficulty:</span>
                    <span className="ml-2 font-medium">{difficulty}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Turns:</span>
                    <span className="ml-2 font-medium">{conversation.turns.length}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Feedback Panel */}
        <AnimatePresence>
          {showFeedback && conversation.feedback && (
            <motion.div
              initial={{ opacity: 0, y: 50 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 50 }}
              className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50"
              onClick={() => setShowFeedback(false)}
            >
              <motion.div
                className="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[80vh] overflow-y-auto"
                onClick={(e) => e.stopPropagation()}
              >
                <div className="p-6">
                  <FeedbackPanel
                    feedback={conversation.feedback}
                    onClose={() => setShowFeedback(false)}
                  />
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Hidden audio element for playback */}
      <audio ref={audioRef} style={{ display: 'none' }} />
    </div>
  );
};

export default RoleplayPage;
