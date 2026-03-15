import { create } from 'zustand';
import client from '../api/client';

interface VocabularyBook {
  id: string;
  name: string;
  description?: string;
  wordCount: number;
  category: string;
}

interface VocabularyState {
  books: VocabularyBook[];
  isLoading: boolean;
  error: string | null;
  fetchBooks: () => Promise<void>;
}

export const useVocabularyStore = create<VocabularyState>((set) => ({
  books: [],
  isLoading: false,
  error: null,

  fetchBooks: async () => {
    set({ isLoading: true, error: null });
    try {
      const response = await client.get('/api/words/books');
      set({ books: response.data, isLoading: false });
    } catch (error) {
      set({ error: '获取词书列表失败', isLoading: false });
    }
  },
}));