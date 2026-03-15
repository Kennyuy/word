import { useState } from 'react';
import { Button, Card } from '@abandon/ui';
import type { LearningMode } from '@/components/learning/ModeSelector';

export interface LearningSettings {
  dailyGoal: number;
  preferredMode: LearningMode;
  showPhonetic: boolean;
  showExamples: boolean;
  autoPlayAudio: boolean;
  hintEnabled: boolean;
}

// 默认设置
const defaultSettings: LearningSettings = {
  dailyGoal: 20,
  preferredMode: 'card',
  showPhonetic: true,
  showExamples: true,
  autoPlayAudio: false,
  hintEnabled: true,
};

export default function Settings() {
  const [settings, setSettings] = useState<LearningSettings>(defaultSettings);
  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    // 保存到本地存储
    localStorage.setItem('learning-settings', JSON.stringify(settings));
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const modes: { key: LearningMode; label: string; icon: string }[] = [
    { key: 'card', label: '卡片模式', icon: '🃏' },
    { key: 'choice', label: '选择题', icon: '📝' },
    { key: 'spelling', label: '拼写模式', icon: '✍️' },
  ];

  return (
    <div className="py-8">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">学习设置</h1>

      {/* 每日目标 */}
      <Card className="mb-6">
        <div className="p-6">
          <h2 className="text-lg font-medium text-gray-900 mb-4">每日学习目标</h2>
          <p className="text-sm text-gray-500 mb-4">
            设置每天要学习的词汇数量，建议根据个人时间安排设置合理目标。
          </p>
          <div className="flex items-center gap-4">
            <input
              type="number"
              min={5}
              max={200}
              value={settings.dailyGoal}
              onChange={(e) =>
                setSettings({
                  ...settings,
                  dailyGoal: Math.min(200, Math.max(5, parseInt(e.target.value) || 20)),
                })
              }
              className="w-24 px-3 py-2 border border-gray-300 rounded-md focus:border-primary-500 focus:outline-none"
            />
            <span className="text-gray-600">词/天</span>
          </div>
          <div className="mt-4 flex gap-2">
            {[20, 50, 100].map((num) => (
              <button
                key={num}
                onClick={() => setSettings({ ...settings, dailyGoal: num })}
                className={`px-3 py-1 rounded-md text-sm ${
                  settings.dailyGoal === num
                    ? 'bg-primary-100 text-primary-700'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
              >
                {num}词
              </button>
            ))}
          </div>
        </div>
      </Card>

      {/* 首选学习模式 */}
      <Card className="mb-6">
        <div className="p-6">
          <h2 className="text-lg font-medium text-gray-900 mb-4">首选学习模式</h2>
          <p className="text-sm text-gray-500 mb-4">
            选择开始学习时默认使用的模式。
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            {modes.map((mode) => (
              <button
                key={mode.key}
                onClick={() => setSettings({ ...settings, preferredMode: mode.key })}
                className={`p-4 rounded-lg border-2 text-left transition-all ${
                  settings.preferredMode === mode.key
                    ? 'border-primary-500 bg-primary-50'
                    : 'border-gray-200 hover:border-gray-300'
                }`}
              >
                <div className="flex items-center gap-2">
                  <span className="text-xl">{mode.icon}</span>
                  <span className="font-medium text-gray-900">{mode.label}</span>
                </div>
              </button>
            ))}
          </div>
        </div>
      </Card>

      {/* 显示设置 */}
      <Card className="mb-6">
        <div className="p-6">
          <h2 className="text-lg font-medium text-gray-900 mb-4">显示设置</h2>
          <div className="space-y-4">
            <ToggleOption
              label="显示音标"
              description="在学习卡片上显示单词音标"
              checked={settings.showPhonetic}
              onChange={(checked) => setSettings({ ...settings, showPhonetic: checked })}
            />
            <ToggleOption
              label="显示例句"
              description="在学习卡片上显示单词例句"
              checked={settings.showExamples}
              onChange={(checked) => setSettings({ ...settings, showExamples: checked })}
            />
            <ToggleOption
              label="自动播放发音"
              description="显示单词时自动播放发音"
              checked={settings.autoPlayAudio}
              onChange={(checked) => setSettings({ ...settings, autoPlayAudio: checked })}
            />
            <ToggleOption
              label="拼写提示"
              description="拼写模式下允许使用提示功能"
              checked={settings.hintEnabled}
              onChange={(checked) => setSettings({ ...settings, hintEnabled: checked })}
            />
          </div>
        </div>
      </Card>

      {/* 保存按钮 */}
      <div className="flex items-center gap-4">
        <Button variant="primary" onClick={handleSave}>
          保存设置
        </Button>
        {saved && <span className="text-green-600 text-sm">✓ 已保存</span>}
      </div>
    </div>
  );
}

// 开关选项组件
interface ToggleOptionProps {
  label: string;
  description: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
}

function ToggleOption({ label, description, checked, onChange }: ToggleOptionProps) {
  return (
    <div className="flex items-center justify-between">
      <div>
        <div className="font-medium text-gray-900">{label}</div>
        <div className="text-sm text-gray-500">{description}</div>
      </div>
      <button
        onClick={() => onChange(!checked)}
        className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
          checked ? 'bg-primary-600' : 'bg-gray-200'
        }`}
      >
        <span
          className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
            checked ? 'translate-x-6' : 'translate-x-1'
          }`}
        />
      </button>
    </div>
  );
}