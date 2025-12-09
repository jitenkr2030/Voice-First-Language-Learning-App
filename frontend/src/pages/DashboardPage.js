"""
Dashboard Page - Main user dashboard with overview and quick actions
"""

import React, { useEffect, useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { motion } from 'framer-motion';
import { 
  Mic, 
  BookOpen, 
  Target, 
  TrendingUp, 
  Play, 
  Calendar,
  Award,
  Users,
  Clock,
  BarChart3
} from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { selectUser, selectProfile } from '../store/slices/authSlice';
import { selectRoleplayStats } from '../store/slices/roleplaySlice';
import { selectProgress } from '../store/slices/progressSlice';
import StatCard from '../components/dashboard/StatCard';
import QuickAction from '../components/dashboard/QuickAction';
import RecentActivity from '../components/dashboard/RecentActivity';
import LearningStreak from '../components/dashboard/LearningStreak';
import ProgressChart from '../components/dashboard/ProgressChart';
import RecommendedLessons from '../components/dashboard/RecommendedLessons';

const DashboardPage = () => {
  const dispatch = useDispatch();
  const { user } = useAuth();
  const profile = useSelector(selectProfile);
  const roleplayStats = useSelector(selectRoleplayStats);
  const progressData = useSelector(selectProgress);
  
  const [dashboardData, setDashboardData] = useState({
    todayStats: {
      sessionsCompleted: 0,
      minutesStudied: 0,
      newWords: 0,
      currentStreak: 0
    },
    weeklyProgress: [],
    recentAchievements: [],
    upcomingLessons: []
  });

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      // Mock data - in real app, this would be API calls
      setDashboardData({
        todayStats: {
          sessionsCompleted: 3,
          minutesStudied: 45,
          newWords: 12,
          currentStreak: 7
        },
        weeklyProgress: [
          { day: 'Mon', minutes: 30, score: 85 },
          { day: 'Tue', minutes: 45, score: 78 },
          { day: 'Wed', minutes: 20, score: 92 },
          { day: 'Thu', minutes: 60, score: 88 },
          { day: 'Fri', minutes: 40, score: 75 },
          { day: 'Sat', minutes: 50, score: 90 },
          { day: 'Sun', minutes: 45, score: 85 }
        ],
        recentAchievements: [
          { type: 'streak', title: '7-Day Learning Streak', description: 'Great consistency!' },
          { type: 'score', title: 'High Score Achievement', description: 'Scored 90% in roleplay' },
          { type: 'vocabulary', title: 'Vocabulary Master', description: 'Learned 50 new words this week' }
        ],
        upcomingLessons: [
          { id: 1, title: 'Job Interview Practice', type: 'Roleplay', duration: 15, difficulty: 'Intermediate' },
          { id: 2, title: 'Pronunciation Drills', type: 'Speaking', duration: 10, difficulty: 'Beginner' },
          { id: 3, title: 'Business English Grammar', type: 'Lesson', duration: 20, difficulty: 'Advanced' }
        ]
      });
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    }
  };

  const quickActions = [
    {
      id: 'start_roleplay',
      title: 'Start Roleplay',
      description: 'Practice conversations with AI',
      icon: Mic,
      color: 'bg-blue-500',
      action: () => window.location.href = '/roleplay'
    },
    {
      id: 'speaking_practice',
      title: 'Speaking Practice',
      description: 'Improve pronunciation and fluency',
      icon: Target,
      color: 'bg-green-500',
      action: () => window.location.href = '/speaking-practice'
    },
    {
      id: 'take_lesson',
      title: 'Take a Lesson',
      description: 'Structured learning content',
      icon: BookOpen,
      color: 'bg-purple-500',
      action: () => window.location.href = '/lessons'
    },
    {
      id: 'view_progress',
      title: 'View Progress',
      description: 'Track your learning journey',
      icon: TrendingUp,
      color: 'bg-orange-500',
      action: () => window.location.href = '/progress'
    }
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Welcome back, {user?.full_name?.split(' ')[0] || 'Student'}!
              </h1>
              <p className="mt-1 text-sm text-gray-600">
                Ready to continue your {profile.target_language} learning journey?
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-right">
                <div className="text-sm text-gray-600">Current Level</div>
                <div className="text-lg font-semibold text-blue-600">{profile.current_level}</div>
              </div>
              <div className="text-right">
                <div className="text-sm text-gray-600">Daily Goal</div>
                <div className="text-lg font-semibold text-green-600">{profile.daily_goal_minutes} min</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Quick Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatCard
            title="Today's Sessions"
            value={dashboardData.todayStats.sessionsCompleted}
            icon={Play}
            color="blue"
            trend="+12%"
          />
          <StatCard
            title="Minutes Studied"
            value={dashboardData.todayStats.minutesStudied}
            icon={Clock}
            color="green"
            trend="+8%"
          />
          <StatCard
            title="New Words"
            value={dashboardData.todayStats.newWords}
            icon={Award}
            color="purple"
            trend="+25%"
          />
          <StatCard
            title="Learning Streak"
            value={`${dashboardData.todayStats.currentStreak} days`}
            icon={Calendar}
            color="orange"
            trend="New!"
          />
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column - Main Actions & Progress */}
          <div className="lg:col-span-2 space-y-8">
            {/* Quick Actions */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Quick Actions</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {quickActions.map((action, index) => (
                  <QuickAction key={action.id} action={action} index={index} />
                ))}
              </div>
            </motion.div>

            {/* Weekly Progress Chart */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="bg-white rounded-lg shadow p-6"
            >
              <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
                <BarChart3 className="h-5 w-5 mr-2 text-blue-500" />
                Weekly Progress
              </h2>
              <ProgressChart data={dashboardData.weeklyProgress} />
            </motion.div>

            {/* Learning Streak */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
            >
              <LearningStreak currentStreak={dashboardData.todayStats.currentStreak} />
            </motion.div>
          </div>

          {/* Right Column - Sidebar Content */}
          <div className="space-y-6">
            {/* Recent Activity */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.4 }}
            >
              <RecentActivity />
            </motion.div>

            {/* Recommended Lessons */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.5 }}
            >
              <RecommendedLessons lessons={dashboardData.upcomingLessons} />
            </motion.div>

            {/* Achievements */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.6 }}
              className="bg-white rounded-lg shadow p-6"
            >
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <Award className="h-5 w-5 mr-2 text-yellow-500" />
                Recent Achievements
              </h3>
              <div className="space-y-3">
                {dashboardData.recentAchievements.map((achievement, index) => (
                  <div key={index} className="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg">
                    <div className="flex-shrink-0">
                      <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                        achievement.type === 'streak' ? 'bg-orange-100 text-orange-600' :
                        achievement.type === 'score' ? 'bg-green-100 text-green-600' :
                        'bg-purple-100 text-purple-600'
                      }`}>
                        <Award className="h-4 w-4" />
                      </div>
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-medium text-gray-900">{achievement.title}</p>
                      <p className="text-xs text-gray-600">{achievement.description}</p>
                    </div>
                  </div>
                ))}
              </div>
            </motion.div>

            {/* Institute Info (if user is part of institute) */}
            {user?.user_type === 'teacher' && (
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.7 }}
                className="bg-blue-50 rounded-lg p-6"
              >
                <h3 className="text-lg font-semibold text-blue-900 mb-2 flex items-center">
                  <Users className="h-5 w-5 mr-2" />
                  Institute Dashboard
                </h3>
                <p className="text-sm text-blue-700 mb-4">
                  Manage your classes and track student progress
                </p>
                <button
                  onClick={() => window.location.href = '/teacher'}
                  className="w-full bg-blue-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-blue-700 transition-colors"
                >
                  Open Dashboard
                </button>
              </motion.div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
