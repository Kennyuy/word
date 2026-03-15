/**
 * 成就解锁动画组件
 */

import { useEffect, useState } from 'react';

export interface AchievementUnlockProps {
  achievement: {
    id: number;
    name: string;
    description: string;
    icon: string | null;
    points: number;
  };
  onClose: () => void;
  autoClose?: boolean;
  autoCloseDelay?: number;
}

export function AchievementUnlock({
  achievement,
  onClose,
  autoClose = true,
  autoCloseDelay = 5000,
}: AchievementUnlockProps) {
  const [isVisible, setIsVisible] = useState(false);
  const [isClosing, setIsClosing] = useState(false);

  useEffect(() => {
    // 延迟显示动画
    const showTimer = setTimeout(() => setIsVisible(true), 100);

    // 自动关闭
    let closeTimer: ReturnType<typeof setTimeout>;
    if (autoClose) {
      closeTimer = setTimeout(() => handleClose(), autoCloseDelay);
    }

    return () => {
      clearTimeout(showTimer);
      if (closeTimer) clearTimeout(closeTimer);
    };
  }, [autoClose, autoCloseDelay]);

  const handleClose = () => {
    setIsClosing(true);
    setTimeout(() => {
      onClose();
    }, 300);
  };

  return (
    <div
      className={`fixed inset-0 z-50 flex items-center justify-center p-4 transition-all duration-300 ${
        isVisible && !isClosing ? 'bg-black/50' : 'bg-transparent'
      }`}
      onClick={handleClose}
    >
      <div
        className={`relative bg-white rounded-2xl shadow-2xl p-6 max-w-sm w-full transform transition-all duration-500 ${
          isVisible && !isClosing
            ? 'scale-100 opacity-100 translate-y-0'
            : 'scale-75 opacity-0 translate-y-8'
        }`}
        onClick={(e) => e.stopPropagation()}
      >
        {/* 背景装饰 */}
        <div className="absolute inset-0 bg-gradient-to-br from-yellow-100 via-orange-50 to-primary-100 rounded-2xl opacity-50" />

        {/* 内容 */}
        <div className="relative text-center">
          {/* 庆祝图标 */}
          <div className="text-6xl mb-4 animate-bounce">🎉</div>

          {/* 解锁文字 */}
          <div className="text-sm font-medium text-primary-600 mb-2">
            成就解锁！
          </div>

          {/* 成就图标 */}
          <div className="w-20 h-20 mx-auto mb-4 rounded-full bg-gradient-to-br from-yellow-400 to-orange-500 flex items-center justify-center text-4xl shadow-lg">
            {achievement.icon || '🏆'}
          </div>

          {/* 成就名称 */}
          <h3 className="text-xl font-bold text-gray-900 mb-2">
            {achievement.name}
          </h3>

          {/* 成就描述 */}
          <p className="text-gray-600 mb-4">
            {achievement.description}
          </p>

          {/* 积分奖励 */}
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-yellow-100 rounded-full">
            <span className="text-yellow-600 font-bold">+{achievement.points}</span>
            <span className="text-yellow-700 text-sm">积分</span>
          </div>

          {/* 关闭按钮 */}
          <button
            onClick={handleClose}
            className="mt-6 w-full py-2 px-4 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition-colors text-sm font-medium"
          >
            太棒了！
          </button>
        </div>

        {/* 星星装饰 */}
        <div className="absolute -top-2 -left-2 text-2xl animate-pulse">⭐</div>
        <div className="absolute -top-1 -right-3 text-xl animate-pulse delay-100">✨</div>
        <div className="absolute -bottom-2 left-4 text-lg animate-pulse delay-200">🌟</div>
      </div>
    </div>
  );
}

/**
 * 成就解锁通知（小型）
 */
export function AchievementNotification({
  achievement,
  onClose,
}: AchievementUnlockProps) {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setIsVisible(true), 100);
    return () => clearTimeout(timer);
  }, []);

  return (
    <div
      className={`fixed top-4 right-4 z-50 transform transition-all duration-300 ${
        isVisible ? 'translate-x-0 opacity-100' : 'translate-x-full opacity-0'
      }`}
    >
      <div className="bg-white rounded-lg shadow-lg border border-yellow-200 p-4 max-w-xs flex items-center gap-3">
        <div className="w-12 h-12 rounded-full bg-gradient-to-br from-yellow-400 to-orange-500 flex items-center justify-center text-2xl flex-shrink-0">
          {achievement.icon || '🏆'}
        </div>
        <div className="flex-1 min-w-0">
          <div className="text-xs text-primary-600 font-medium">成就解锁</div>
          <div className="font-semibold text-gray-900 truncate">{achievement.name}</div>
          <div className="text-xs text-yellow-600 font-medium">+{achievement.points}积分</div>
        </div>
        <button
          onClick={onClose}
          className="text-gray-400 hover:text-gray-600 flex-shrink-0"
        >
          ✕
        </button>
      </div>
    </div>
  );
}

export default AchievementUnlock;