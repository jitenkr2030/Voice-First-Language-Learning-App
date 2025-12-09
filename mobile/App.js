"""
Voice-First Language Learning Mobile App
Main application component with navigation and state management
"""

import React, { useEffect, useState } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { createDrawerNavigator } from '@react-navigation/drawer';
import { StatusBar } from 'expo-status-bar';
import { Provider } from 'react-redux';
import FlashMessage from 'react-native-flash-message';
import { store } from './src/store/store';

// Screens
import AuthScreen from './src/screens/AuthScreen';
import DashboardScreen from './src/screens/DashboardScreen';
import RoleplayScreen from './src/screens/RoleplayScreen';
import SpeakingPracticeScreen from './src/screens/SpeakingPracticeScreen';
import LessonsScreen from './src/screens/LessonsScreen';
import ProgressScreen from './src/screens/ProgressScreen';
import ProfileScreen from './src/screens/ProfileScreen';
import SettingsScreen from './src/screens/SettingsScreen';
import InstituteScreen from './src/screens/InstituteScreen';

// Navigation
import TabBarIcon from './src/components/navigation/TabBarIcon';
import CustomDrawerContent from './src/components/navigation/CustomDrawerContent';

// Styles
import { theme } from './src/styles/theme';

const Stack = createStackNavigator();
const Tab = createBottomTabNavigator();
const Drawer = createDrawerNavigator();

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);

  useEffect(() => {
    // Check authentication status on app start
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      // Check stored authentication
      const token = await AsyncStorage.getItem('token');
      if (token) {
        setIsAuthenticated(true);
        // Load user data
        // const userData = await authService.getCurrentUser();
        // setUser(userData);
      }
    } catch (error) {
      console.error('Auth check failed:', error);
    }
  };

  return (
    <Provider store={store}>
      <NavigationContainer>
        <StatusBar style="light" backgroundColor={theme.colors.primary} />
        {isAuthenticated ? (
          <AuthenticatedApp user={user} />
        ) : (
          <AuthStack />
        )}
        <FlashMessage position="top" />
      </NavigationContainer>
    </Provider>
  );
}

function AuthenticatedApp({ user }) {
  if (user?.user_type === 'institute_admin' || user?.user_type === 'teacher') {
    return <InstituteStack user={user} />;
  }

  return (
    <Drawer.Navigator
      drawerContent={(props) => <CustomDrawerContent {...props} user={user} />}
      screenOptions={{
        headerShown: false,
        drawerStyle: {
          backgroundColor: theme.colors.surface,
          width: 280,
        },
        drawerActiveBackgroundColor: theme.colors.primary + '20',
        drawerActiveTintColor: theme.colors.primary,
        drawerInactiveTintColor: theme.colors.text.secondary,
      }}
    >
      <Drawer.Screen
        name="MainTabs"
        component={MainTabNavigator}
        options={{
          title: 'Dashboard',
          drawerIcon: ({ color, size }) => (
            <TabBarIcon name="dashboard" color={color} size={size} />
          ),
        }}
      />
      <Drawer.Screen
        name="Progress"
        component={ProgressScreen}
        options={{
          title: 'My Progress',
          drawerIcon: ({ color, size }) => (
            <TabBarIcon name="trending-up" color={color} size={size} />
          ),
        }}
      />
      <Drawer.Screen
        name="Profile"
        component={ProfileScreen}
        options={{
          title: 'Profile',
          drawerIcon: ({ color, size }) => (
            <TabBarIcon name="person" color={color} size={size} />
          ),
        }}
      />
      <Drawer.Screen
        name="Settings"
        component={SettingsScreen}
        options={{
          title: 'Settings',
          drawerIcon: ({ color, size }) => (
            <TabBarIcon name="settings" color={color} size={size} />
          ),
        }}
      />
      {user?.user_type === 'institute_admin' && (
        <Drawer.Screen
          name="Institute"
          component={InstituteScreen}
          options={{
            title: 'Institute Dashboard',
            drawerIcon: ({ color, size }) => (
              <TabBarIcon name="business" color={color} size={size} />
            ),
          }}
        />
      )}
      {user?.user_type === 'teacher' && (
        <Drawer.Screen
          name="Teacher"
          component={InstituteScreen}
          options={{
            title: 'Teacher Dashboard',
            drawerIcon: ({ color, size }) => (
              <TabBarIcon name="school" color={color} size={size} />
            ),
          }}
        />
      )}
    </Drawer.Navigator>
  );
}

function MainTabNavigator() {
  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        tabBarIcon: ({ focused, color, size }) => {
          let iconName;

          if (route.name === 'Dashboard') {
            iconName = focused ? 'home' : 'home-outline';
          } else if (route.name === 'Roleplay') {
            iconName = focused ? 'mic' : 'mic-outline';
          } else if (route.name === 'Practice') {
            iconName = focused ? 'radio-button-on' : 'radio-button-off';
          } else if (route.name === 'Lessons') {
            iconName = focused ? 'book' : 'book-outline';
          }

          return <TabBarIcon name={iconName} color={color} size={size} />;
        },
        tabBarActiveTintColor: theme.colors.primary,
        tabBarInactiveTintColor: theme.colors.text.secondary,
        tabBarStyle: {
          backgroundColor: theme.colors.surface,
          borderTopColor: theme.colors.border,
          height: 60,
          paddingBottom: 8,
          paddingTop: 8,
        },
        tabBarLabelStyle: {
          fontSize: 12,
          fontWeight: '500',
        },
        headerShown: false,
      })}
    >
      <Tab.Screen 
        name="Dashboard" 
        component={DashboardScreen}
        options={{ tabBarLabel: 'Home' }}
      />
      <Tab.Screen 
        name="Roleplay" 
        component={RoleplayScreen}
        options={{ tabBarLabel: 'Roleplay' }}
      />
      <Tab.Screen 
        name="Practice" 
        component={SpeakingPracticeScreen}
        options={{ tabBarLabel: 'Practice' }}
      />
      <Tab.Screen 
        name="Lessons" 
        component={LessonsScreen}
        options={{ tabBarLabel: 'Lessons' }}
      />
    </Tab.Navigator>
  );
}

function AuthStack() {
  return (
    <Stack.Navigator
      screenOptions={{
        headerShown: false,
        cardStyle: { backgroundColor: theme.colors.background },
      }}
    >
      <Stack.Screen name="Auth" component={AuthScreen} />
    </Stack.Navigator>
  );
}

function InstituteStack({ user }) {
  return (
    <Stack.Navigator
      screenOptions={{
        headerStyle: {
          backgroundColor: theme.colors.primary,
        },
        headerTintColor: '#fff',
        headerTitleStyle: {
          fontWeight: 'bold',
        },
      }}
    >
      <Stack.Screen 
        name="InstituteDashboard" 
        component={InstituteScreen}
        options={{ title: `${user?.user_type === 'teacher' ? 'Teacher' : 'Institute'} Dashboard` }}
      />
      <Stack.Screen name="Students" component={ProfileScreen} />
      <Stack.Screen name="Analytics" component={ProgressScreen} />
    </Stack.Navigator>
  );
}

export default App;
