# 词库浏览页面UI设计文档

## 页面概述

词库浏览页面是用户选择和管理学习词书的核心页面，支持预置词书和自定义词库。

---

## 页面结构

```
┌─────────────────────────────────────────────────────────────────┐
│  Header: 词库                                      [搜索] [筛选] │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │   四级词汇   │  │   六级词汇   │  │   托福词汇   │             │
│  │   4500词    │  │   5500词    │  │   8000词    │             │
│  │   已学 45%  │  │   已学 12%  │  │   未开始    │             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
│                                                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │   雅思词汇   │  │   GRE词汇   │  │  自定义词库  │             │
│  │   7000词    │  │  10000词    │  │    +添加    │             │
│  │   已学 30%  │  │   未开始    │  │             │             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 组件拆分

### 1. VocabularyList 页面组件

**文件路径**: `src/pages/Vocabulary/index.tsx`

**职责**:
- 渲染词库列表
- 处理搜索和筛选
- 管理词库选择状态

**Props**: 无（使用store管理状态）

**状态**:
```typescript
interface VocabularyListState {
  vocabularies: Vocabulary[];      // 词库列表
  searchQuery: string;             // 搜索关键词
  selectedCategory: string | null; // 选中的分类
  loading: boolean;                // 加载状态
}
```

---

### 2. VocabularyCard 卡片组件

**文件路径**: `src/pages/Vocabulary/components/VocabularyCard.tsx`

**职责**:
- 展示单个词库信息
- 显示学习进度
- 处理点击事件

**Props**:
```typescript
interface VocabularyCardProps {
  id: string;
  name: string;           // 词库名称
  wordCount: number;      // 词汇总数
  learnedCount: number;   // 已学数量
  description?: string;   // 描述
  coverImage?: string;    // 封面图
  category: VocabularyCategory;  // 分类
  onClick: (id: string) => void;
}

type VocabularyCategory = 'preset' | 'custom';
```

**UI结构**:
```
┌─────────────────────────────┐
│  [封面图]                    │
│                             │
│  四级词汇                    │
│  大学英语四级核心词汇         │
│                             │
│  4500词 · 已学 45%          │
│  ┌─────────────────────┐   │
│  │████████░░░░░░░░░░░░░│   │
│  └─────────────────────┘   │
└─────────────────────────────┘
```

---

### 3. SearchBar 搜索组件

**文件路径**: `src/components/ui/SearchBar.tsx`

**职责**:
- 搜索词库
- 防抖处理

**Props**:
```typescript
interface SearchBarProps {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
}
```

---

### 4. CategoryFilter 分类筛选组件

**文件路径**: `src/pages/Vocabulary/components/CategoryFilter.tsx`

**职责**:
- 按分类筛选词库
- 支持多选

**Props**:
```typescript
interface CategoryFilterProps {
  categories: Category[];
  selected: string[];
  onChange: (selected: string[]) => void;
}

interface Category {
  id: string;
  name: string;
  icon?: string;
}
```

---

### 5. AddVocabularyModal 添加词库弹窗

**文件路径**: `src/pages/Vocabulary/components/AddVocabularyModal.tsx`

**职责**:
- 创建自定义词库
- 导入词库文件

**Props**:
```typescript
interface AddVocabularyModalProps {
  visible: boolean;
  onClose: () => void;
  onSubmit: (data: CreateVocabularyData) => void;
}

interface CreateVocabularyData {
  name: string;
  description?: string;
  file?: File;  // 导入文件
}
```

**UI结构**:
```
┌─────────────────────────────────────┐
│  创建词库                       [X] │
├─────────────────────────────────────┤
│                                     │
│  词库名称 *                         │
│  ┌─────────────────────────────┐   │
│  │                             │   │
│  └─────────────────────────────┘   │
│                                     │
│  描述                               │
│  ┌─────────────────────────────┐   │
│  │                             │   │
│  └─────────────────────────────┘   │
│                                     │
│  导入词汇文件                       │
│  ┌─────────────────────────────┐   │
│  │  点击或拖拽上传文件          │   │
│  │  支持 .txt, .csv, .xlsx     │   │
│  └─────────────────────────────┘   │
│                                     │
│           [取消]  [创建]            │
└─────────────────────────────────────┘
```

---

## 词汇详情页面

### 页面结构

```
┌─────────────────────────────────────────────────────────────────┐
│  ← 返回    四级词汇                              [搜索] [设置]  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  总计: 4500词  已学: 2025词  掌握: 890词  生词: 1585词          │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  [全部] [已学] [未学] [已掌握] [生词]        [A-Z] [词频] │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ abandon     v. 放弃，抛弃                      [认识]    │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ ability     n. 能力，才能                      [认识]    │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ abnormal    adj. 反常的，不正常的              [不认识]  │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ ...                                                      │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│                      [开始学习]                                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 组件清单

| 组件名 | 路径 | 说明 |
|--------|------|------|
| VocabularyList | `pages/Vocabulary/index.tsx` | 词库列表页 |
| VocabularyCard | `pages/Vocabulary/components/VocabularyCard.tsx` | 词库卡片 |
| VocabularyDetail | `pages/Vocabulary/Detail.tsx` | 词汇详情页 |
| WordListItem | `pages/Vocabulary/components/WordListItem.tsx` | 词汇列表项 |
| SearchBar | `components/ui/SearchBar.tsx` | 搜索框 |
| CategoryFilter | `pages/Vocabulary/components/CategoryFilter.tsx` | 分类筛选 |
| AddVocabularyModal | `pages/Vocabulary/components/AddVocabularyModal.tsx` | 添加词库弹窗 |
| ProgressRing | `components/ui/ProgressRing.tsx` | 环形进度条 |

---

## 交互设计

### 词库卡片点击
1. 点击卡片 → 进入词汇详情页
2. 长按卡片 → 显示操作菜单（置顶/删除/分享）

### 词汇列表项点击
1. 点击单词 → 展开详细释义
2. 点击"认识/不认识" → 更新词汇状态

### 搜索交互
1. 输入关键词 → 实时过滤列表（300ms防抖）
2. 清空输入 → 恢复完整列表

---

## API 依赖

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/vocabularies` | GET | 获取词库列表 |
| `/api/vocabularies/:id` | GET | 获取词库详情 |
| `/api/vocabularies/:id/words` | GET | 获取词汇列表 |
| `/api/vocabularies` | POST | 创建自定义词库 |
| `/api/vocabularies/:id` | DELETE | 删除词库 |

---

## 响应式设计

| 断点 | 卡片列数 | 说明 |
|------|----------|------|
| < 640px | 1列 | 移动端 |
| 640px - 1024px | 2列 | 平板 |
| > 1024px | 3-4列 | 桌面端 |

---

## 状态管理

```typescript
// src/store/vocabularyStore.ts
interface VocabularyState {
  vocabularies: Vocabulary[];
  currentVocabulary: Vocabulary | null;
  words: Word[];
  filters: {
    status: WordStatus | null;
    category: string | null;
  };
  // Actions
  fetchVocabularies: () => Promise<void>;
  fetchVocabularyDetail: (id: string) => Promise<void>;
  updateWordStatus: (wordId: string, status: WordStatus) => Promise<void>;
}

type WordStatus = 'new' | 'learning' | 'mastered' | 'forgotten';
```

---

## 下一步

1. 确认UI设计是否满足需求
2. 开始编写组件代码（依赖安装完成后）