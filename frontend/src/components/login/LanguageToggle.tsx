'use client';

import { useLocale } from 'next-intl';
import { useRouter, usePathname } from 'next/navigation';

/**
 * LanguageToggle — polished pill-style toggle with globe icon.
 */
export function LanguageToggle() {
  const locale = useLocale();
  const router = useRouter();
  const pathname = usePathname();

  const targetLocale = locale === 'en' ? 'ur' : 'en';

  const switchLocale = () => {
    if (!pathname) return;
    const newPath = pathname.replace(`/${locale}`, `/${targetLocale}`);
    router.push(newPath);
  };

  return (
    <button
      type="button"
      onClick={switchLocale}
      className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-semibold rounded-full
                 border border-slate-200 bg-slate-100 text-slate-600
                 hover:bg-slate-200 hover:text-slate-800
                 active:scale-95
                 transition-all duration-200 ease-out
                 focus:outline-none focus:ring-2 focus:ring-blue-500/40 focus:ring-offset-1"
      aria-label={`Switch to ${targetLocale === 'en' ? 'English' : 'اردو'}`}
    >
      {/* Globe icon */}
      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Zm0 0v-9" />
        <path strokeLinecap="round" strokeLinejoin="round" d="M6.5 6.5 12 21m0 0 5.5-14.5M3 12h18" />
      </svg>
      {targetLocale === 'en' ? 'English' : 'اردو'}
    </button>
  );
}
