import { View, StyleSheet } from 'react-native';
import React from 'react';
import { Skeleton } from './Skeleton';

interface SkeletonListProps {
  count?: number;
}

export function SkeletonList({ count = 3 }: SkeletonListProps) {
  return (
    <View style={styles.container}>
      {Array.from({ length: count }).map((_, index) => (
        <View key={index} style={styles.item}>
          <Skeleton width={60} height={60} borderRadius={30} style={styles.avatar} />
          <View style={styles.content}>
            <Skeleton width="60%" height={16} style={styles.title} />
            <Skeleton width="80%" height={14} style={styles.subtitle} />
          </View>
        </View>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    padding: 16,
  },
  item: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  avatar: {
    marginRight: 12,
  },
  content: {
    flex: 1,
  },
  title: {
    marginBottom: 8,
  },
  subtitle: {},
});