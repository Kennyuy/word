import { Link } from 'react-router-dom';
import { useAuthStore } from '@/store';

export default function Home() {
  const { isAuthenticated } = useAuthStore();

  return (
    <div className="flex flex-col items-center justify-center py-12">
      <h1 className="text-4xl font-bold text-gray-900">
        Welcome to Abandon
      </h1>
      <p className="mt-4 text-lg text-gray-600">
        AI-powered vocabulary learning with spaced repetition
      </p>

      {!isAuthenticated && (
        <div className="mt-8 flex gap-4">
          <Link
            to="/register"
            className="rounded-md bg-primary-600 px-6 py-3 text-base font-medium text-white hover:bg-primary-700"
          >
            Get Started
          </Link>
          <Link
            to="/login"
            className="rounded-md border border-gray-300 bg-white px-6 py-3 text-base font-medium text-gray-700 hover:bg-gray-50"
          >
            Login
          </Link>
        </div>
      )}

      {isAuthenticated && (
        <div className="mt-8">
          <Link
            to="/learn"
            className="rounded-md bg-primary-600 px-6 py-3 text-base font-medium text-white hover:bg-primary-700"
          >
            Start Learning
          </Link>
        </div>
      )}

      <div className="mt-16 grid gap-8 sm:grid-cols-2 lg:grid-cols-4">
        <FeatureCard
          title="SM-2 Algorithm"
          description="Scientific spaced repetition for optimal retention"
        />
        <FeatureCard
          title="Multiple Modes"
          description="Flashcards, quizzes, spelling, and listening practice"
        />
        <FeatureCard
          title="Rich Vocabulary"
          description="CET-4/6, TOEFL, GRE, IELTS word lists included"
        />
        <FeatureCard
          title="Progress Tracking"
          description="Visual analytics and achievement system"
        />
      </div>
    </div>
  );
}

function FeatureCard({ title, description }: { title: string; description: string }) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-6 shadow-sm">
      <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
      <p className="mt-2 text-sm text-gray-600">{description}</p>
    </div>
  );
}