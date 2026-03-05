import { Link } from 'react-router-dom';

export default function Learn() {
  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center">
      <div className="text-center">
        <h1 className="text-2xl font-bold text-gray-900">开始学习</h1>
        <p className="mt-2 text-gray-600">选择一个词库开始学习</p>

        <Link
          to="/vocabulary"
          className="mt-6 inline-block rounded-md bg-primary-600 px-6 py-2 text-sm font-medium text-white hover:bg-primary-700"
        >
          选择词库
        </Link>
      </div>
    </div>
  );
}