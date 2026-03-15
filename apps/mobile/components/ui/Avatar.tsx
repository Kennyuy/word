import { View, Text, Image, StyleSheet } from 'react-native';
import React from 'react';

type AvatarSize = 'xs' | 'sm' | 'md' | 'lg' | 'xl';

interface AvatarProps {
  source?: { uri: string };
  name?: string;
  size?: AvatarSize;
}

const sizeStyles: Record<AvatarSize, { width: number; height: number; fontSize: number }> = {
  xs: { width: 24, height: 24, fontSize: 10 },
  sm: { width: 32, height: 32, fontSize: 12 },
  md: { width: 40, height: 40, fontSize: 14 },
  lg: { width: 48, height: 48, fontSize: 16 },
  xl: { width: 64, height: 64, fontSize: 20 },
};

export function Avatar({ source, name, size = 'md' }: AvatarProps) {
  const sizeStyle = sizeStyles[size];
  const initial = name?.charAt(0).toUpperCase() || '?';

  return (
    <View style={[styles.container, { width: sizeStyle.width, height: sizeStyle.height }]}>
      {source ? (
        <Image source={source} style={[styles.image, { width: sizeStyle.width, height: sizeStyle.height }]} />
      ) : (
        <Text style={[styles.initial, { fontSize: sizeStyle.fontSize }]}>{initial}</Text>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    borderRadius: 9999,
    backgroundColor: '#6366f1',
    justifyContent: 'center',
    alignItems: 'center',
    overflow: 'hidden',
  },
  image: {
    borderRadius: 9999,
  },
  initial: {
    color: '#fff',
    fontWeight: '600',
  },
});