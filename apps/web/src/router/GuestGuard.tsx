import { Navigate } from 'react-router-dom';
import { useAuthStore } from '@/store';

interface GuestGuardProps {
  redirectPath?: string;
}

/**
 * 游客守卫组件
 * 已登录用户无法访问登录/注册页面
 */
export default function GuestGuard({ redirectPath = '/' }: GuestGuardProps) {
  const { isAuthenticated } = useAuthStore();

  if (isAuthenticated) {
    return <Navigate to={redirectPath} replace />;
  }

  return null;
}