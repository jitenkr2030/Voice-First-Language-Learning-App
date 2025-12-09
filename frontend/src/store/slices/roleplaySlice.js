"""
Roleplay Slice - Redux state management for roleplay sessions
"""

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import roleplayAPI from '../../services/roleplayAPI';

// Async thunks
export const generateRoleplay = createAsyncThunk(
  'roleplay/generateRoleplay',
  async ({ scenario, difficulty }, { rejectWithValue }) => {
    try {
      const response = await roleplayAPI.generateRoleplay({ scenario, difficulty });
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to generate roleplay');
    }
  }
);

export const submitSpeechResponse = createAsyncThunk(
  'roleplay/submitSpeechResponse',
  async ({ sessionId, audioBlob, userInput }, { rejectWithValue }) => {
    try {
      const response = await roleplayAPI.submitSpeechResponse(sessionId, audioBlob, userInput);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to process speech');
    }
  }
);

export const getRoleplaySessions = createAsyncThunk(
  'roleplay/getRoleplaySessions',
  async ({ page = 1, limit = 10 }, { rejectWithValue }) => {
    try {
      const response = await roleplayAPI.getSessions({ page, limit });
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to get sessions');
    }
  }
);

export const getRoleplayScenario = createAsyncThunk(
  'roleplay/getRoleplayScenario',
  async (scenarioId, { rejectWithValue }) => {
    try {
      const response = await roleplayAPI.getScenario(scenarioId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to get scenario');
    }
  }
);

export const getRoleplayStats = createAsyncThunk(
  'roleplay/getRoleplayStats',
  async ({ timeframe = '30d' }, { rejectWithValue }) => {
    try {
      const response = await roleplayAPI.getStats(timeframe);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to get stats');
    }
  }
);

const initialState = {
  currentSession: null,
  scenarios: [],
  sessions: [],
  stats: {
    total_sessions: 0,
    average_score: 0,
    improvement_trend: [],
    common_challenges: [],
  },
  availableScenarios: [
    {
      id: 'job_interview',
      name: 'Job Interview',
      description: 'Practice professional interviews',
      difficulty: 'intermediate',
      icon: 'briefcase',
      estimatedTime: 15,
      category: 'professional'
    },
    {
      id: 'visa_interview',
      name: 'Visa Interview',
      description: 'Practice visa application interviews',
      difficulty: 'advanced',
      icon: 'passport',
      estimatedTime: 10,
      category: 'formal'
    },
    {
      id: 'customer_support',
      name: 'Customer Support',
      description: 'Handle customer complaints professionally',
      difficulty: 'intermediate',
      icon: 'headphones',
      estimatedTime: 12,
      category: 'service'
    },
    {
      id: 'hospital_conversation',
      name: 'Hospital Visit',
      description: 'Medical consultation conversations',
      difficulty: 'beginner',
      icon: 'stethoscope',
      estimatedTime: 8,
      category: 'medical'
    },
    {
      id: 'restaurant_order',
      name: 'Restaurant Ordering',
      description: 'Food ordering and dining etiquette',
      difficulty: 'beginner',
      icon: 'utensils',
      estimatedTime: 5,
      category: 'casual'
    },
    {
      id: 'hotel_booking',
      name: 'Hotel Services',
      description: 'Hotel check-in and service requests',
      difficulty: 'intermediate',
      icon: 'building',
      estimatedTime: 10,
      category: 'service'
    }
  ],
  loading: false,
  error: null,
  recording: {
    isRecording: false,
    audioBlob: null,
    duration: 0,
    level: 0
  },
  conversation: {
    turns: [],
    currentTurn: 0,
    status: 'idle', // idle, active, paused, completed
    score: null,
    feedback: null
  }
};

const roleplaySlice = createSlice({
  name: 'roleplay',
  initialState,
  reducers: {
    startRecording: (state) => {
      state.recording.isRecording = true;
      state.recording.duration = 0;
    },
    stopRecording: (state) => {
      state.recording.isRecording = false;
    },
    setRecordingLevel: (state, action) => {
      state.recording.level = action.payload;
    },
    setAudioBlob: (state, action) => {
      state.recording.audioBlob = action.payload;
    },
    updateConversation: (state, action) => {
      const { turn, speaker, text, type, audioUrl } = action.payload;
      state.conversation.turns.push({
        turn,
        speaker,
        text,
        type,
        audioUrl,
        timestamp: Date.now()
      });
      state.conversation.currentTurn = turn;
    },
    setConversationStatus: (state, action) => {
      state.conversation.status = action.payload;
    },
    setConversationScore: (state, action) => {
      state.conversation.score = action.payload;
    },
    setConversationFeedback: (state, action) => {
      state.conversation.feedback = action.payload;
    },
    resetRoleplay: (state) => {
      state.currentSession = null;
      state.conversation = {
        turns: [],
        currentTurn: 0,
        status: 'idle',
        score: null,
        feedback: null
      };
      state.recording = {
        isRecording: false,
        audioBlob: null,
        duration: 0,
        level: 0
      };
      state.error = null;
    },
    clearError: (state) => {
      state.error = null;
    }
  },
  extraReducers: (builder) => {
    builder
      // Generate Roleplay
      .addCase(generateRoleplay.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(generateRoleplay.fulfilled, (state, action) => {
        state.loading = false;
        state.currentSession = action.payload;
        state.conversation.status = 'active';
        
        // Initialize conversation with scenario data
        if (action.payload.scenario) {
          const scenario = action.payload.scenario;
          state.conversation.turns = scenario.initial_dialogue?.map((turn, index) => ({
            turn: index,
            speaker: turn.speaker,
            text: turn.text,
            type: turn.type,
            audioUrl: action.payload.audio_files?.[index]?.audio_path,
            timestamp: Date.now()
          })) || [];
        }
      })
      .addCase(generateRoleplay.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Submit Speech Response
      .addCase(submitSpeechResponse.pending, (state) => {
        state.loading = true;
      })
      .addCase(submitSpeechResponse.fulfilled, (state, action) => {
        state.loading = false;
        
        // Add user response to conversation
        state.conversation.turns.push({
          turn: state.conversation.currentTurn + 1,
          speaker: 'student',
          text: action.payload.transcription,
          type: 'student_response',
          analysis: action.payload.analysis,
          timestamp: Date.now()
        });
        
        // Add AI response
        if (action.payload.ai_response) {
          state.conversation.turns.push({
            turn: state.conversation.currentTurn + 2,
            speaker: 'ai_character',
            text: action.payload.ai_response.response_text,
            type: 'ai_response',
            audioUrl: action.payload.ai_response.audio_path,
            timestamp: Date.now()
          });
        }
        
        state.conversation.currentTurn += 2;
        
        // Update score and feedback
        if (action.payload.analysis) {
          state.conversation.score = action.payload.analysis.overall_score;
          state.conversation.feedback = action.payload.feedback;
        }
      })
      .addCase(submitSpeechResponse.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Get Sessions
      .addCase(getRoleplaySessions.pending, (state) => {
        state.loading = true;
      })
      .addCase(getRoleplaySessions.fulfilled, (state, action) => {
        state.loading = false;
        state.sessions = action.payload.sessions || [];
      })
      .addCase(getRoleplaySessions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Get Stats
      .addCase(getRoleplayStats.fulfilled, (state, action) => {
        state.stats = { ...state.stats, ...action.payload };
      });
  },
});

export const {
  startRecording,
  stopRecording,
  setRecordingLevel,
  setAudioBlob,
  updateConversation,
  setConversationStatus,
  setConversationScore,
  setConversationFeedback,
  resetRoleplay,
  clearError
} = roleplaySlice.actions;

// Selectors
export const selectRoleplay = (state) => state.roleplay;
export const selectCurrentSession = (state) => state.roleplay.currentSession;
export const selectConversation = (state) => state.roleplay.conversation;
export const selectAvailableScenarios = (state) => state.roleplay.availableScenarios;
export const selectRecording = (state) => state.roleplay.recording;
export const selectRoleplayLoading = (state) => state.roleplay.loading;
export const selectRoleplayError = (state) => state.roleplay.error;
export const selectRoleplayStats = (state) => state.roleplay.stats;

export default roleplaySlice.reducer;
