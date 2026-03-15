import { useState } from 'react';
import { Outlet, Link, useLocation } from 'react-router-dom';
import { useAuthStore } from '@/store';

export default function Layout() {
  const { isAuthenticated, user, logout } = useAuthStore();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const location = useLocation();

  const navItems = [
    { path: '/vocabulary', label: '词库', icon: '📚' },
    { path: '/learn', label: '学习', icon: '📖' },
    { path: '/stats', label: '统计', icon: '📊' },
    { path: '/achievements', label: '成就', icon: '🏆' },
    { path: '/favorites', label: '生词本', icon: '⭐' },
    { path: '/leaderboard', label: '排行', icon: '🏅' },
  ];

  const isActive = (path: string) => location.pathname === path || location.pathname.startsWith(path + '/');

  return (
    <div className="min-h-screen bg-gray-50">
      {/* 桌面端顶部导航 */}
      <header className="bg-white shadow-sm hidden sm:block">
        <div className="mx-auto max-w-7xl px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <Link to="/" className="text-xl font-bold text-primary-600">
              Abandon
            </Link>
            <nav className="flex items-center gap-6">
              {isAuthenticated ? (
                <>
                  {navItems.map((item) => (
                    <Link
                      key={item.path}
                      to={item.path}
                      className={`text-sm font-medium transition-colors ${
                        isActive(item.path)
                          ? 'text-primary-600'
                          : 'text-gray-600 hover:text-gray-900'
                      }`}
                    >
                      {item.label}
                    </Link>
                  ))}
                  <div className="flex items-center gap-3 ml-4 pl-4 border-l border-gray-200">
                    <span className="text-sm text-gray-600">{user?.username}</span>
                    <button
                      onClick={logout}
                      className="rounded-md bg-gray-200 px-3 py-1.5 text-sm font-medium text-gray-700 hover:bg-gray-300"
                    >
                      退出
                    </button>
                  </div>
                </>
              ) : (
                <>
                  <Link
                    to="/login"
                    className="text-sm font-medium text-gray-600 hover:text-gray-900"
                  >
                    登录
                  </Link>
                  <Link
                    to="/register"
                    className="rounded-md bg-primary-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-primary-700"
                  >
                    注册
                  </Link>
                </>
              )}
            </nav>
          </div>
        </div>
      </header>

      {/* 移动端顶部导航 */}
      <header className="bg-white shadow-sm sm:hidden">
        <div className="px-4 py-3 flex items-center justify-between">
          <Link to="/" className="text-lg font-bold text-primary-600">
            Abandon
          </Link>
          {isAuthenticated ? (
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 rounded-md text-gray-600 hover:bg-gray-100"
            >
              <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                {mobileMenuOpen ? (
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                ) : (
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                )}
              </svg>
            </button>
          ) : (
            <Link
              to="/login"
              className="rounded-md bg-primary-600 px-3 py-1.5 text-sm font-medium text-white"
            >
              登录
            </Link>
          )}
        </div>

        {/* 移动端菜单 */}
        {mobileMenuOpen && isAuthenticated && (
          <div className="border-t border-gray-200 bg-white">
            <nav className="px-4 py-3 space-y-1">
              {navItems.map((item) => (
                <Link
                  key={item.path}
                  to={item.path}
                  onClick={() => setMobileMenuOpen(false)}
                  className={`flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium ${
                    isActive(item.path)
                      ? 'bg-primary-50 text-primary-600'
                      : 'text-gray-600 hover:bg-gray-50'
                  }`}
                >
                  <span>{item.icon}</span>
                  {item.label}
                </Link>
              ))}
              <button
                onClick={() => {
                  setMobileMenuOpen(false);
                  logout();
                }}
                className="flex items-center gap-3 w-full px-3 py-2 rounded-md text-sm font-medium text-gray-600 hover:bg-gray-50"
              >
                <span>🚪</span>
                退出登录
              </button>
            </nav>
          </div>
        )}
      </header>

      {/* 主内容区 */}
      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8 pb-20 sm:pb-6">
        <Outlet />
      </main>

      {/* 移动端底部导航 */}
      {isAuthenticated && (
        <nav className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 sm:hidden">
          <div className="flex justify-around py-2">
            {navItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`flex flex-col items-center py-1 px-3 ${
                  isActive(item.path)
                    ? 'text-primary-600'
                    : 'text-gray-500'
                }`}
              >
                <span className="text-xl">{item.icon}</span>
                <span className="text-xs mt-1">{item.label}</span>
              </Link>
            ))}
          </div>
        </nav>
      )}
    </div>
  );
}