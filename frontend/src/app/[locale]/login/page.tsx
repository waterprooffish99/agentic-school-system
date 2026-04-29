import { getTranslations } from 'next-intl/server';
import { LoginFormClient } from '@/components/login/LoginFormClient';

/**
 * Login page — premium EdTech design.
 *
 * - Soft slate gradient background
 * - Centered floating card with subtle shadow
 * - Gradient brand logo text
 * - Clean, modern typography
 */
export default async function LoginPage() {
  const t = await getTranslations('App');

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 px-4 py-12 relative overflow-hidden">
      {/* Decorative background blobs */}
      <div className="absolute top-0 left-0 w-96 h-96 bg-blue-200/30 rounded-full blur-3xl -translate-x-1/2 -translate-y-1/2" />
      <div className="absolute bottom-0 right-0 w-[32rem] h-[32rem] bg-indigo-200/20 rounded-full blur-3xl translate-x-1/3 translate-y-1/3" />

      {/* Main content */}
      <div className="relative z-10 w-full max-w-md animate-[fade-in_0.6s_ease-out]">
        {/* Brand Header */}
        <div className="text-center mb-8">
          {/* Logo / Icon */}
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-blue-600 to-indigo-600 shadow-lg shadow-blue-500/30 mb-6">
            <svg
              className="w-8 h-8 text-white"
              fill="none"
              stroke="currentColor"
              strokeWidth={2}
              viewBox="0 0 24 24"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M4.26 10.147a60.436 60.436 0 0 0-.491 6.347A48.627 48.627 0 0 1 12 20.904a48.627 48.627 0 0 1 8.232-4.41 60.46 60.46 0 0 0-.491-6.347m-15.482 0a50.57 50.57 0 0 0-2.658-.813A59.905 59.905 0 0 1 12 3.493a59.902 59.902 0 0 1 10.399 5.84c-.896.248-1.783.52-2.658.814m-15.482 0A50.697 50.697 0 0 1 12 13.489a50.702 50.702 0 0 1 7.74-3.342M6.75 15a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm0 0v-3.675A55.378 55.378 0 0 1 12 8.443m-7.007 11.55A5.981 5.981 0 0 0 6.75 15.75v-1.5"
              />
            </svg>
          </div>

          {/* Gradient Title */}
          <h1 className="text-3xl sm:text-4xl font-extrabold bg-clip-text text-transparent bg-gradient-to-r from-blue-600 to-indigo-600 tracking-tight">
            {t('name')}
          </h1>
          <p className="text-sm sm:text-base text-slate-500 mt-2 font-medium">
            {t('tagline')}
          </p>
        </div>

        {/* Floating Card */}
        <div className="bg-white/80 backdrop-blur-xl rounded-2xl shadow-2xl border border-slate-100 p-1">
          <LoginFormClient />
        </div>

        {/* Footer Note */}
        <p className="text-center text-xs text-slate-400 mt-6">
          © {new Date().getFullYear()} {t('name')}. All rights reserved.
        </p>
      </div>
    </div>
  );
}
