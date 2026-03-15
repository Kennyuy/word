export type LearningMode = 'card' | 'choice' | 'spelling';

export interface ModeSelectorProps {
  currentMode: LearningMode;
  onModeChange: (mode: LearningMode) => void;
  availableModes?: LearningMode[];
}

interface ModeOption {
  key: LearningMode;
  label: string;
  description: string;
  icon: string;
}

const allModes: ModeOption[] = [
  {
    key: 'card',
    label: '卡片模式',
    description: '翻转卡片学习，适合初次学习',
    icon: '🃏',
  },
  {
    key: 'choice',
    label: '选择题',
    description: '四选一测试，巩固记忆',
    icon: '📝',
  },
  {
    key: 'spelling',
    label: '拼写模式',
    description: '根据释义拼写单词',
    icon: '✍️',
  },
];

export function ModeSelector({
  currentMode,
  onModeChange,
  availableModes = ['card', 'choice', 'spelling'],
}: ModeSelectorProps) {
  const modes = allModes.filter((m) => availableModes.includes(m.key));

  return (
    <div className="mb-6">
      <h3 className="text-sm font-medium text-gray-700 mb-3">选择学习模式</h3>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        {modes.map((mode) => (
          <button
            key={mode.key}
            onClick={() => onModeChange(mode.key)}
            className={`p-4 rounded-lg border-2 text-left transition-all ${
              currentMode === mode.key
                ? 'border-primary-500 bg-primary-50'
                : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
            }`}
          >
            <div className="flex items-center gap-3">
              <span className="text-2xl">{mode.icon}</span>
              <div>
                <div
                  className={`font-medium ${
                    currentMode === mode.key ? 'text-primary-700' : 'text-gray-900'
                  }`}
                >
                  {mode.label}
                </div>
                <div className="text-xs text-gray-500 mt-0.5">{mode.description}</div>
              </div>
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}

// 紧凑型模式选择器（用于学习过程中快速切换）
export function ModeSelectorCompact({
  currentMode,
  onModeChange,
  availableModes = ['card', 'choice', 'spelling'],
}: ModeSelectorProps) {
  const modes = allModes.filter((m) => availableModes.includes(m.key));

  return (
    <div className="flex items-center gap-2 p-1 bg-gray-100 rounded-lg">
      {modes.map((mode) => (
        <button
          key={mode.key}
          onClick={() => onModeChange(mode.key)}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-sm font-medium transition-all ${
            currentMode === mode.key
              ? 'bg-white text-primary-700 shadow-sm'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          <span>{mode.icon}</span>
          <span className="hidden sm:inline">{mode.label}</span>
        </button>
      ))}
    </div>
  );
}

export default ModeSelector;