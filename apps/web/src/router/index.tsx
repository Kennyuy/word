import { createBrowserRouter, Navigate } from 'react-router-dom';
import Layout from '@/components/layout/Layout';
import Home from '@/pages/Home';
import Login from '@/pages/auth/Login';
import Register from '@/pages/auth/Register';
import VocabularyList from '@/pages/Vocabulary';
import VocabularyDetail from '@/pages/Vocabulary/Detail';
import Learn from '@/pages/Learn';
import LearnResult from '@/pages/LearnResult';
import Profile from '@/pages/Profile';
import Favorites from '@/pages/Favorites';
import Settings from '@/pages/Settings';
import Stats from '@/pages/Stats';
import Achievements from '@/pages/Achievements';
import Leaderboard from '@/pages/Leaderboard';
import Report from '@/pages/Report';
import AuthGuard from './AuthGuard';
import GuestGuard from './GuestGuard';

export const router = createBrowserRouter([
  // 公开页面
  {
    path: '/',
    element: <Layout />,
    children: [
      {
        index: true,
        element: <Home />,
      },
    ],
  },
  // 游客页面（登录/注册）
  {
    element: <GuestGuard />,
    children: [
      {
        path: '/login',
        element: <Login />,
      },
      {
        path: '/register',
        element: <Register />,
      },
    ],
  },
  // 需要认证的页面
  {
    element: <AuthGuard />,
    children: [
      {
        element: <Layout />,
        children: [
          {
            path: '/vocabulary',
            element: <VocabularyList />,
          },
          {
            path: '/vocabulary/:id',
            element: <VocabularyDetail />,
          },
          {
            path: '/learn',
            element: <Learn />,
          },
          {
            path: '/learn/result',
            element: <LearnResult />,
          },
          {
            path: '/favorites',
            element: <Favorites />,
          },
          {
            path: '/settings',
            element: <Settings />,
          },
          {
            path: '/profile',
            element: <Profile />,
          },
          {
            path: '/stats',
            element: <Stats />,
          },
          {
            path: '/achievements',
            element: <Achievements />,
          },
          {
            path: '/leaderboard',
            element: <Leaderboard />,
          },
          {
            path: '/report',
            element: <Report />,
          },
        ],
      },
    ],
  },
  // 404页面
  {
    path: '*',
    element: <Navigate to="/" replace />,
  },
]);