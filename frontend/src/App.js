"""
Voice-First Language Learning App - React Frontend
Main application component with routing and global state
"""

import React, { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Provider } from 'react-redux';
import { Toaster } from 'react-hot-toast';
import { store } from './store/store';
import { useAuth } from './hooks/useAuth';

// Components
import Navbar from './components/layout/Navbar';
import Sidebar from './components/layout/Sidebar';
import LoadingSpinner from './components/common/LoadingSpinner';

// Pages
import HomePage from './pages/HomePage';
import LoginPage from './pages/auth/LoginPage';
import RegisterPage from './pages/auth/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import RoleplayPage from './pages/RoleplayPage';
import SpeakingPracticePage from './pages/SpeakingPracticePage';
import LessonsPage from './pages/LessonsPage';
import ProgressPage from './pages/ProgressPage';
import InstituteDashboard from './pages/institute/InstituteDashboard';
import TeacherDashboard from './pages/institute/TeacherDashboard';
import SettingsPage from './pages/SettingsPage';
import ProfilePage from './pages/ProfilePage';

// Styles
import './styles/global.css';

function App() {
  return (
    <Provider store={store}>
      <Router>
        <div className="App">
          <AppContent />
          <Toaster 
            position="top-right"
            toastOptions={{
              duration: 4000,
              style: {
                background: '#333',
                color: '#fff',
              },
              success: {
                duration: 3000,
                iconTheme: {
                  primary: '#4ade80',
                  secondary: '#fff',
                },
              },
              error: {
                duration: 5000,
                iconTheme: {
                  primary: '#ef4444',
                  secondary: '#fff',
                },
              },
            }}
          />
        </div>
      </Router>
    </Provider>
  );
}

function AppContent() {
  const { user, loading, checkAuth } = useAuth();

  useEffect(() => {
    checkAuth();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="large" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {user && <Navbar />}
      
      <div className={`flex ${user ? 'pt-16' : ''}`}>
        {user && (
          <>
            <Sidebar />
            <main className={`flex-1 transition-all duration-300 ${user ? 'ml-64' : 'ml-0'}`}>
              <div className="p-6">
                <AppRoutes user={user} />
              </div>
            </main>
          </>
        )}
        
        {!user && (
          <main className="w-full">
            <AppRoutes user={null} />
          </main>
        )}
      </div>
    </div>
  );
}

function AppRoutes({ user }) {
  if (!user) {
    return (
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    );
  }

  return (
    <Routes>
      <Route path="/" element={<DashboardPage />} />
      <Route path="/dashboard" element={<DashboardPage />} />
      
      {/* Learning Features */}
      <Route path="/roleplay" element={<RoleplayPage />} />
      <Route path="/roleplay/:scenario" element={<RoleplayPage />} />
      <Route path="/speaking-practice" element={<SpeakingPracticePage />} />
      <Route path="/lessons" element={<LessonsPage />} />
      <Route path="/lessons/:lessonId" element={<LessonsPage />} />
      
      {/* Progress & Analytics */}
      <Route path="/progress" element={<ProgressPage />} />
      
      {/* Institute Features */}
      {user.user_type === 'institute_admin' && (
        <Route path="/institute" element={<InstituteDashboard />} />
      )}
      {user.user_type === 'teacher' && (
        <Route path="/teacher" element={<TeacherDashboard />} />
      )}
      
      {/* User Management */}
      <Route path="/profile" element={<ProfilePage />} />
      <Route path="/settings" element={<SettingsPage />} />
      
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}

export default App;
