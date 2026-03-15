import type { HTMLAttributes, ReactNode } from 'react';
import { cn } from '../../utils';

export interface TextProps extends HTMLAttributes<HTMLParagraphElement> {
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';
  weight?: 'normal' | 'medium' | 'semibold' | 'bold';
  color?: 'default' | 'muted' | 'primary' | 'danger';
  as?: 'p' | 'span' | 'div';
  children: ReactNode;
}

const sizeStyles = {
  xs: 'text-xs',
  sm: 'text-sm',
  md: 'text-base',
  lg: 'text-lg',
  xl: 'text-xl',
};

const weightStyles = {
  normal: 'font-normal',
  medium: 'font-medium',
  semibold: 'font-semibold',
  bold: 'font-bold',
};

const colorStyles = {
  default: 'text-gray-900',
  muted: 'text-gray-500',
  primary: 'text-primary-600',
  danger: 'text-red-600',
};

export function Text({
  size = 'md',
  weight = 'normal',
  color = 'default',
  as: Component = 'p',
  className,
  children,
  ...props
}: TextProps) {
  return (
    <Component
      className={cn(
        sizeStyles[size],
        weightStyles[weight],
        colorStyles[color],
        className
      )}
      {...props}
    >
      {children}
    </Component>
  );
}

export default Text;