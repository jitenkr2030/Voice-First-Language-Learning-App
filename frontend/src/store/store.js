"""
Redux Store Configuration
Global state management for the voice learning app
"""

import { configureStore } from '@reduxjs/toolkit';
import authReducer from './slices/authSlice';
import roleplayReducer from './slices/roleplaySlice';
import speechReducer from './slices/speechSlice';
import lessonsReducer from './slices/lessonsSlice';
import progressReducer from './slices/progressSlice';
import instituteReducer from './slices/instituteSlice';
import uiReducer from './slices/uiSlice';

export const store = configureStore({
  reducer: {
    auth: authReducer,
    roleplay: roleplayReducer,
    speech: speechReducer,
    lessons: lessonsReducer,
    progress: progressReducer,
    institute: instituteReducer,
    ui: uiReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['persist/PERSIST'],
      },
    }),
  devTools: process.env.NODE_ENV !== 'production',
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
