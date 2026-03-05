import { View, Text, StyleSheet } from 'react-native';
import React from 'react';

export default function Index() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>Abandon</Text>
      <Text style={styles.subtitle}>智能背单词应用</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#f5f5f5',
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#6366f1',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    color: '#666',
  },
});