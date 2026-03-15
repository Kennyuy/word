import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import React from 'react';

type AlertVariant = 'info' | 'success' | 'warning' | 'error';

interface AlertProps {
  children: React.ReactNode;
  title?: string;
  variant?: AlertVariant;
  onClose?: () => void;
}

const variantStyles: Record<AlertVariant, { bg: string; border: string; text: string }> = {
  info: { bg: '#eff6ff', border: '#3b82f6', text: '#1e40af' },
  success: { bg: '#f0fdf4', border: '#22c55e', text: '#166534' },
  warning: { bg: '#fffbeb', border: '#f59e0b', text: '#92400e' },
  error: { bg: '#fef2f2', border: '#ef4444', text: '#991b1b' },
};

export function Alert({ children, title, variant = 'info', onClose }: AlertProps) {
  const styles = variantStyles[variant];

  return (
    <View style={[alertStyles.container, { backgroundColor: styles.bg, borderLeftColor: styles.border }]}>
      {title && <Text style={[alertStyles.title, { color: styles.text }]}>{title}</Text>}
      <Text style={[alertStyles.message, { color: styles.text }]}>{children}</Text>
      {onClose && (
        <TouchableOpacity style={alertStyles.closeButton} onPress={onClose}>
          <Text style={{ color: styles.text }}>×</Text>
        </TouchableOpacity>
      )}
    </View>
  );
}

const alertStyles = StyleSheet.create({
  container: {
    padding: 16,
    borderRadius: 8,
    borderLeftWidth: 4,
    marginBottom: 12,
  },
  title: {
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 4,
  },
  message: {
    fontSize: 14,
  },
  closeButton: {
    position: 'absolute',
    top: 12,
    right: 12,
  },
});