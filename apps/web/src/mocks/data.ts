/**
 * Mock数据 - 用于开发阶段测试
 */

import type { Word, WordBook, WordBookDetail, UserWordBook } from '../api/modules/words';
import type { UserWord, TodayWords, LearningStats, Achievement, CalendarDay } from '../api/modules/learning';

// ============ 词库Mock数据 ============

export const mockWords: Word[] = [
  {
    id: 1,
    word: 'abandon',
    phonetic_us: 'əˈbændən',
    phonetic_uk: 'əˈbændən',
    definitions: [
      {
        id: 1,
        word_id: 1,
        pos: 'v.',
        definition: 'to give up completely; forsake',
        definition_cn: '放弃，抛弃',
        example: 'He abandoned his family and went abroad.',
        example_cn: '他抛弃了家人出国了。',
      },
      {
        id: 2,
        word_id: 1,
        pos: 'n.',
        definition: 'complete lack of inhibition or restraint',
        definition_cn: '放纵，无拘无束',
        example: 'She danced with abandon.',
        example_cn: '她尽情地跳舞。',
      },
    ],
  },
  {
    id: 2,
    word: 'ability',
    phonetic_us: 'əˈbɪləti',
    phonetic_uk: 'əˈbɪlɪti',
    definitions: [
      {
        id: 3,
        word_id: 2,
        pos: 'n.',
        definition: 'the capacity to do something',
        definition_cn: '能力，才能',
        example: 'She has the ability to solve complex problems.',
        example_cn: '她有解决复杂问题的能力。',
      },
    ],
  },
  {
    id: 3,
    word: 'abnormal',
    phonetic_us: 'æbˈnɔːrml',
    phonetic_uk: 'æbˈnɔːml',
    definitions: [
      {
        id: 4,
        word_id: 3,
        pos: 'adj.',
        definition: 'deviating from what is normal',
        definition_cn: '反常的，不正常的',
        example: 'The abnormal weather caused many problems.',
        example_cn: '反常的天气造成了许多问题。',
      },
    ],
  },
  {
    id: 4,
    word: 'abolish',
    phonetic_us: 'əˈbɑːlɪʃ',
    phonetic_uk: 'əˈbɒlɪʃ',
    definitions: [
      {
        id: 5,
        word_id: 4,
        pos: 'v.',
        definition: 'to put an end to formally',
        definition_cn: '废除，废止',
        example: 'Slavery was abolished in 1865.',
        example_cn: '奴隶制于1865年被废除。',
      },
    ],
  },
  {
    id: 5,
    word: 'abstract',
    phonetic_us: 'ˈæbstrækt',
    phonetic_uk: 'ˈæbstrækt',
    definitions: [
      {
        id: 6,
        word_id: 5,
        pos: 'adj.',
        definition: 'existing in thought rather than matter',
        definition_cn: '抽象的',
        example: 'Beauty is an abstract concept.',
        example_cn: '美是一个抽象的概念。',
      },
    ],
  },
];

export const mockWordBooks: WordBook[] = [
  {
    id: 1,
    name: '四级核心词汇',
    description: '大学英语四级考试核心词汇，共4500词',
    cover_url: null,
    author: 'Abandon',
    word_count: 4500,
    is_public: true,
    created_at: '2024-01-01T00:00:00',
  },
  {
    id: 2,
    name: '六级核心词汇',
    description: '大学英语六级考试核心词汇，共5500词',
    cover_url: null,
    author: 'Abandon',
    word_count: 5500,
    is_public: true,
    created_at: '2024-01-01T00:00:00',
  },
  {
    id: 3,
    name: '托福高频词汇',
    description: '托福考试高频词汇精选，共8000词',
    cover_url: null,
    author: 'Abandon',
    word_count: 8000,
    is_public: true,
    created_at: '2024-01-01T00:00:00',
  },
  {
    id: 4,
    name: '雅思核心词汇',
    description: '雅思考试核心词汇，共7000词',
    cover_url: null,
    author: 'Abandon',
    word_count: 7000,
    is_public: true,
    created_at: '2024-01-01T00:00:00',
  },
  {
    id: 5,
    name: 'GRE核心词汇',
    description: 'GRE考试核心词汇，共10000词',
    cover_url: null,
    author: 'Abandon',
    word_count: 10000,
    is_public: true,
    created_at: '2024-01-01T00:00:00',
  },
];

export const mockWordBookDetail: WordBookDetail = {
  id: 1,
  name: '四级核心词汇',
  description: '大学英语四级考试核心词汇，共4500词',
  cover_url: null,
  author: 'Abandon',
  word_count: 4500,
  is_public: true,
  created_at: '2024-01-01T00:00:00',
  words: mockWords,
};

export const mockUserWordBooks: UserWordBook[] = [
  {
    id: 1,
    book_id: 1,
    book_name: '四级核心词汇',
    progress: 45,
    daily_goal: 20,
    word_count: 4500,
  },
  {
    id: 2,
    book_id: 3,
    book_name: '托福高频词汇',
    progress: 12,
    daily_goal: 30,
    word_count: 8000,
  },
];

// ============ 学习Mock数据 ============

export const mockUserWords: UserWord[] = [
  {
    id: 1,
    word_id: 1,
    word: 'abandon',
    status: 1,
    mastery_level: 0.6,
    easiness_factor: 2.5,
    interval: 3,
    next_review_at: '2024-03-06',
  },
  {
    id: 2,
    word_id: 2,
    word: 'ability',
    status: 2,
    mastery_level: 0.9,
    easiness_factor: 2.6,
    interval: 7,
    next_review_at: '2024-03-10',
  },
  {
    id: 3,
    word_id: 3,
    word: 'abnormal',
    status: 0,
    mastery_level: 0,
    easiness_factor: 2.5,
    interval: 1,
    next_review_at: null,
  },
  {
    id: 4,
    word_id: 4,
    word: 'abolish',
    status: 1,
    mastery_level: 0.3,
    easiness_factor: 2.4,
    interval: 2,
    next_review_at: '2024-03-05',
  },
  {
    id: 5,
    word_id: 5,
    word: 'abstract',
    status: 0,
    mastery_level: 0,
    easiness_factor: 2.5,
    interval: 1,
    next_review_at: null,
  },
];

export const mockTodayWords: TodayWords = {
  new_words: mockUserWords.filter((w) => w.status === 0),
  review_words: mockUserWords.filter((w) => w.status !== 0),
  total_new: 2,
  total_review: 3,
};

export const mockLearningStats: LearningStats = {
  total_words: 1250,
  mastered_words: 458,
  learning_words: 312,
  new_words: 480,
  total_study_time: 36000,
  total_days: 45,
  current_streak: 7,
  longest_streak: 15,
  accuracy: 85.5,
};

export const mockAchievements: Achievement[] = [
  {
    id: 1,
    code: 'first_word',
    name: '初学者',
    description: '学习第一个单词',
    icon: '🎯',
    points: 10,
    unlocked: true,
    unlocked_at: '2024-01-15T10:00:00',
  },
  {
    id: 2,
    code: 'hundred_words',
    name: '词汇达人',
    description: '累计学习100个单词',
    icon: '📚',
    points: 50,
    unlocked: true,
    unlocked_at: '2024-02-01T14:30:00',
  },
  {
    id: 3,
    code: 'seven_days',
    name: '坚持不懈',
    description: '连续学习7天',
    icon: '🔥',
    points: 30,
    unlocked: true,
    unlocked_at: '2024-03-01T08:00:00',
  },
  {
    id: 4,
    code: 'thousand_words',
    name: '词汇大师',
    description: '累计学习1000个单词',
    icon: '🏆',
    points: 100,
    unlocked: false,
    unlocked_at: null,
  },
  {
    id: 5,
    code: 'thirty_days',
    name: '学习先锋',
    description: '连续学习30天',
    icon: '⭐',
    points: 100,
    unlocked: false,
    unlocked_at: null,
  },
];

export const mockCalendar: CalendarDay[] = [
  { date: '2024-03-01', words_learned: 25, words_reviewed: 40, study_time: 1800, has_record: true },
  { date: '2024-03-02', words_learned: 20, words_reviewed: 35, study_time: 1500, has_record: true },
  { date: '2024-03-03', words_learned: 0, words_reviewed: 0, study_time: 0, has_record: false },
  { date: '2024-03-04', words_learned: 30, words_reviewed: 45, study_time: 2100, has_record: true },
  { date: '2024-03-05', words_learned: 22, words_reviewed: 38, study_time: 1600, has_record: true },
];