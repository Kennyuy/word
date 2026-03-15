import { View, Text, StyleSheet } from 'react-native';
import React from 'react';

type BadgeVariant = 'default' | 'primary' | 'success' | 'warning' | 'danger';
type BadgeSize = 'sm' | 'md';

interface BadgeProps {
  children: React.ReactNode;
  variant?: BadgeVariant;
  size?: BadgeSize;
}

const variantStyles: Record<BadgeVariant, object> = {
  default: { backgroundColor: '#f1f5f9' },
  primary: { backgroundColor: '#eef2ff' },
  success: { backgroundColor: '#dcfce7' },
  warning: { backgroundColor: '#fef3c7' },
  danger: { backgroundColor: '#fee2e2' },
};

const textVariantStyles: Record<BadgeVariant, object> = {
  default: { color: '#475569' },
  primary: { color: '#6366f1' },
  success: { color: '#16a34a' },
  warning: { color: '#d97706' },
  danger: { color: '#dc2626' },
};

const sizeStyles: Record<BadgeSize, object> = {
  sm: { paddingHorizontal: 6, paddingVertical: 2 },
  md: { paddingHorizontal: 10, paddingVertical: 4 },
};

const textSizeStyles: Record<BadgeSize, object> = {
  sm: { fontSize: 11 },
  md: { fontSize: 12 },
};

export function Badge({ children, variant = 'default', size = 'md' }: BadgeProps) {
  return (
    <View style={[styles.badge, variantStyles[variant], sizeStyles[size]]}>
      <Text style={[styles.text, textVariantStyles[variant], textSizeStyles[size]]}>
        {children}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  badge: {
    borderRadius: 9999,
    alignSelf: 'flex-start',
  },
  text: {
    fontWeight: '500',
  },
});