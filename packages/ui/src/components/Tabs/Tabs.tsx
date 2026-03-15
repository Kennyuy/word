import { useState, type ReactNode, type HTMLAttributes } from 'react';
import { cn } from '../../utils';

export interface TabItem {
  key: string;
  label: ReactNode;
  content?: ReactNode;
}

export interface TabsProps extends Omit<HTMLAttributes<HTMLDivElement>, 'onChange'> {
  tabs: TabItem[];
  defaultActiveKey?: string;
  activeKey?: string;
  onChange?: (key: string) => void;
  variant?: 'line' | 'pill';
}

export function Tabs({
  tabs,
  defaultActiveKey,
  activeKey: controlledActiveKey,
  onChange,
  variant = 'line',
  className,
  ...props
}: TabsProps) {
  const [internalActiveKey, setInternalActiveKey] = useState(
    defaultActiveKey ?? tabs[0]?.key ?? ''
  );
  const activeKey = controlledActiveKey ?? internalActiveKey;

  const handleChange = (key: string) => {
    if (controlledActiveKey === undefined) {
      setInternalActiveKey(key);
    }
    onChange?.(key);
  };

  const activeTab = tabs.find((tab) => tab.key === activeKey);

  return (
    <div className={className} {...props}>
      <div
        className={cn(
          'flex',
          variant === 'line' && 'border-b border-gray-200',
          variant === 'pill' && 'gap-1 rounded-lg bg-gray-100 p-1'
        )}
      >
        {tabs.map((tab) => {
          const isActive = tab.key === activeKey;
          return (
            <button
              key={tab.key}
              onClick={() => handleChange(tab.key)}
              className={cn(
                'font-medium transition-colors',
                variant === 'line' && [
                  '-mb-px border-b-2 px-4 py-2 text-sm',
                  isActive
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700',
                ],
                variant === 'pill' && [
                  'rounded-md px-4 py-2 text-sm',
                  isActive
                    ? 'bg-white text-gray-900 shadow-sm'
                    : 'text-gray-600 hover:text-gray-900',
                ]
              )}
            >
              {tab.label}
            </button>
          );
        })}
      </div>
      {activeTab?.content && <div className="mt-4">{activeTab.content}</div>}
    </div>
  );
}

export default Tabs;
