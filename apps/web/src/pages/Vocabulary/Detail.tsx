import { useParams, Link } from 'react-router-dom';

export default function VocabularyDetail() {
  const { id } = useParams<{ id: string }>();

  return (
    <div className="py-8">
      <Link to="/vocabulary" className="text-primary-600 hover:text-primary-700">
        ← 返回词库
      </Link>

      <h1 className="mt-4 text-2xl font-bold text-gray-900">四级词汇</h1>

      <div className="mt-4 flex gap-6 text-sm">
        <div className="rounded-lg bg-gray-50 px-4 py-2">
          <span className="text-gray-500">总计</span>
          <span className="ml-2 font-semibold text-gray-900">4500 词</span>
        </div>
        <div className="rounded-lg bg-green-50 px-4 py-2">
          <span className="text-green-600">已学</span>
          <span className="ml-2 font-semibold text-green-700">0 词</span>
        </div>
        <div className="rounded-lg bg-blue-50 px-4 py-2">
          <span className="text-blue-600">掌握</span>
          <span className="ml-2 font-semibold text-blue-700">0 词</span>
        </div>
      </div>

      <div className="mt-8 flex gap-4">
        <Link
          to="/learn"
          className="rounded-md bg-primary-600 px-6 py-2 text-sm font-medium text-white hover:bg-primary-700"
        >
          开始学习
        </Link>
        <button className="rounded-md border border-gray-300 bg-white px-6 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">
          复习
        </button>
      </div>

      <div className="mt-8">
        <h2 className="text-lg font-semibold text-gray-900">词汇列表</h2>
        <p className="mt-4 text-gray-500 text-center py-8">暂无词汇数据</p>
      </div>
    </div>
  );
}