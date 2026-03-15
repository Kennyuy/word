import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  ActivityIndicator,
} from 'react-native';
import React, { useEffect } from 'react';
import { useRouter } from 'expo-router';
import { useVocabularyStore } from '../../store/vocabulary';

export default function VocabularyScreen() {
  const router = useRouter();
  const { books, isLoading, fetchBooks } = useVocabularyStore();

  useEffect(() => {
    fetchBooks();
  }, []);

  if (isLoading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#6366f1" />
      </View>
    );
  }

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>词库</Text>
        <Text style={styles.subtitle}>选择词书开始学习</Text>
      </View>

      {/* 分类 */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>热门词书</Text>
        {books.length > 0 ? (
          books.map((book) => (
            <TouchableOpacity
              key={book.id}
              style={styles.bookCard}
              onPress={() => router.push(`/vocabulary/${book.id}`)}
            >
              <View style={styles.bookInfo}>
                <Text style={styles.bookName}>{book.name}</Text>
                {book.description && (
                  <Text style={styles.bookDesc} numberOfLines={2}>
                    {book.description}
                  </Text>
                )}
                <View style={styles.bookMeta}>
                  <Text style={styles.bookCount}>{book.wordCount} 词</Text>
                  <Text style={styles.bookCategory}>{book.category}</Text>
                </View>
              </View>
              <Text style={styles.arrow}>→</Text>
            </TouchableOpacity>
          ))
        ) : (
          <View style={styles.emptyContainer}>
            <Text style={styles.emptyText}>暂无词书</Text>
          </View>
        )}
      </View>

      {/* 预置词书 */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>考试词书</Text>
        {[
          { id: 'cet4', name: '四级词汇', count: 4500 },
          { id: 'cet6', name: '六级词汇', count: 5500 },
          { id: 'kaoyan', name: '考研词汇', count: 5500 },
        ].map((item) => (
          <TouchableOpacity key={item.id} style={styles.bookCard}>
            <View style={styles.bookInfo}>
              <Text style={styles.bookName}>{item.name}</Text>
              <Text style={styles.bookCount}>{item.count} 词</Text>
            </View>
            <Text style={styles.arrow}>→</Text>
          </TouchableOpacity>
        ))}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    padding: 20,
    paddingTop: 60,
    backgroundColor: '#6366f1',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
  },
  subtitle: {
    fontSize: 16,
    color: '#e0e7ff',
    marginTop: 4,
  },
  section: {
    padding: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 12,
  },
  bookCard: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fff',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 4,
    elevation: 2,
  },
  bookInfo: {
    flex: 1,
  },
  bookName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
  },
  bookDesc: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 4,
  },
  bookMeta: {
    flexDirection: 'row',
    marginTop: 8,
  },
  bookCount: {
    fontSize: 12,
    color: '#6366f1',
    backgroundColor: '#eef2ff',
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 4,
    marginRight: 8,
  },
  bookCategory: {
    fontSize: 12,
    color: '#64748b',
  },
  arrow: {
    fontSize: 18,
    color: '#cbd5e1',
    marginLeft: 12,
  },
  emptyContainer: {
    alignItems: 'center',
    padding: 20,
  },
  emptyText: {
    fontSize: 14,
    color: '#64748b',
  },
});