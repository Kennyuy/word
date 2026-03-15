import type { ReactNode, HTMLAttributes } from 'react';
import { cn } from '../../utils';

export interface WordCardProps extends HTMLAttributes<HTMLDivElement> {
  word: string;
  phonetic?: string;
  partOfSpeech?: string;
  definition?: string;
  translation?: string;
  examples?: string[];
  status?: 'new' | 'learning' | 'mastered' | 'forgotten';
  children?: ReactNode;
}

const statusStyles = {
  new: 'bg-gray-100 text-gray-600',
  learning: 'bg-yellow-100 text-yellow-700',
  mastered: 'bg-green-100 text-green-700',
  forgotten: 'bg-red-100 text-red-700',
};

const statusLabels = {
  new: '生词',
  learning: '学习中',
  mastered: '已掌握',
  forgotten: '需复习',
};

export function WordCard({
  word,
  phonetic,
  partOfSpeech,
  definition,
  translation,
  examples,
  status,
  children,
  className,
  ...props
}: WordCardProps) {
  return (
    <div
      className={cn(
        'rounded-lg border border-gray-200 bg-white p-4 shadow-sm transition-shadow hover:shadow-md',
        className
      )}
      {...props}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-2">
            <h3 className="text-lg font-semibold text-gray-900">{word}</h3>
            {phonetic && <span className="text-sm text-gray-500">/{phonetic}/</span>}
            {partOfSpeech && (
              <span className="rounded bg-gray-100 px-1.5 py-0.5 text-xs text-gray-600">
                {partOfSpeech}
              </span>
            )}
          </div>

          {definition && (
            <p className="mt-1 text-sm text-gray-600">{definition}</p>
          )}

          {translation && (
            <p className="mt-1 text-sm font-medium text-gray-900">{translation}</p>
          )}
        </div>

        {status && (
          <span className={cn('rounded-full px-2 py-0.5 text-xs font-medium', statusStyles[status])}>
            {statusLabels[status]}
          </span>
        )}
      </div>

      {examples && examples.length > 0 && (
        <div className="mt-3 space-y-1 border-t border-gray-100 pt-3">
          {examples.map((example, index) => (
            <p key={index} className="text-sm text-gray-500 italic">
              {example}
            </p>
          ))}
        </div>
      )}

      {children && <div className="mt-3">{children}</div>}
    </div>
  );
}

export default WordCard;