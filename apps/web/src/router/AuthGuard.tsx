import { Navigate, Outlet } from 'react-router-dom';
import { useAuthStore } from '@/store';

interface AuthGuardProps {
  redirectPath?: string;
}

/**
 * 认证守卫组件
 * 用于保护需要登录才能访问的路由
 */
export default function AuthGuard({ redirectPath = '/login' }: AuthGuardProps) {
  const { isAuthenticated } = useAuthStore();

  if (!isAuthenticated) {
    return <Navigate to={redirectPath} replace />;
  }

  return <Outlet />;
}