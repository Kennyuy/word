import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/store';
import { apiClient } from '@/api';
import { Button, Input } from '@abandon/ui';

export default function Login() {
  const navigate = useNavigate();
  const { setUser, setTokens } = useAuthStore();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const response = await apiClient.post('/login', { email, password });
      const { access_token, refresh_token } = response.data;
      setTokens(access_token, refresh_token);

      // 获取用户信息
      const userResponse = await apiClient.get('/me');
      setUser(userResponse.data);

      navigate('/');
    } catch {
      setError('邮箱或密码错误');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-[80vh] items-center justify-center">
      <div className="w-full max-w-md">
        <h2 className="mb-8 text-center text-2xl font-bold text-gray-900">
          登录账户
        </h2>

        <form onSubmit={handleSubmit} className="space-y-4">
          {error && (
            <div className="rounded-md bg-red-50 p-3 text-sm text-red-600">
              {error}
            </div>
          )}

          <Input
            label="邮箱"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="请输入邮箱"
          />

          <Input
            label="密码"
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="请输入密码"
          />

          <Button type="submit" loading={loading} className="w-full">
            登录
          </Button>
        </form>

        <p className="mt-4 text-center text-sm text-gray-600">
          还没有账户？{' '}
          <Link to="/register" className="font-medium text-primary-600 hover:text-primary-500">
            立即注册
          </Link>
        </p>
      </div>
    </div>
  );
}