export { apiClient } from './client';

// 词库相关API
export {
  // 类型
  type Word,
  type WordDefinition,
  type WordBook,
  type WordBookDetail,
  type WordTag,
  type UserWordBook,
  type PaginatedResponse,
  type GetWordsParams,
  type GetWordBooksParams,
  type CreateWordBookData,
  type AddUserWordBookData,
  // 函数
  getWords,
  getWord,
  getWordBooks,
  createWordBook,
  getWordBook,
  deleteWordBook,
  addWordToBook,
  getTags,
  getMyWordBooks,
  addMyWordBook,
  removeMyWordBook,
} from './modules/words';

// 学习相关API
export {
  // 类型
  type UserWord,
  type TodayWords,
  type LearningRecord,
  type LearningRecordCreate,
  type DailyStats,
  type CalendarDay,
  type Achievement,
  type LearningStats,
  // 函数
  getTodayWords,
  submitReview,
  getLearningStats,
  getDailyStats,
  getCalendar,
  getAchievements,
  startSession,
} from './modules/learning';