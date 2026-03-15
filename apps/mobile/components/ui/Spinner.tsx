import { View, ActivityIndicator, StyleSheet } from 'react-native';
import React from 'react';

type SpinnerSize = 'sm' | 'md' | 'lg';

interface SpinnerProps {
  size?: SpinnerSize;
  color?: string;
}

const sizeMap: Record<SpinnerSize, number> = {
  sm: 16,
  md: 24,
  lg: 36,
};

export function Spinner({ size = 'md', color = '#6366f1' }: SpinnerProps) {
  return (
    <View style={styles.container}>
      <ActivityIndicator size={sizeMap[size]} color={color} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    justifyContent: 'center',
    alignItems: 'center',
  },
});