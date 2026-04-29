'use client';

import { useState } from 'react';
import { useTranslations } from 'next-intl';
import { useAuth } from '@/providers/AuthProvider';
import { LanguageToggle } from './LanguageToggle';
import { FormField } from './FormField';

/**
 * LoginFormClient — premium EdTech design.
 *
 * - Clean white card with subtle gradient accents
 * - Polished input fields with soft backgrounds
 * - Gradient submit button with hover lift effect
 * - Smooth transitions throughout
 */
export function LoginFormClient() {
  const t = useTranslations('Login');
  const { login, isLoading } = useAuth();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [tenantId, setTenantId] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!email.trim()) {
      setError(t('error.invalid'));
      return;
    }
    if (!password) {
      setError(t('error.invalid'));
      return;
    }
    if (!tenantId.trim()) {
      setError(t('error.tenant'));
      return;
    }

    setIsSubmitting(true);
    try {
      await login(email.trim(), password, tenantId.trim());
    } catch (err) {
      const message = err instanceof Error ? err.message : t('error.unknown');
      if (message.includes('Invalid token') || message.includes('invalid_token')) {
        setError(t('error.invalid'));
      } else if (message.includes('tenant')) {
        setError(t('error.tenant'));
      } else if (message.includes('Connection') || message.includes('fetch')) {
        setError(t('error.network'));
      } else {
        setError(t('error.unknown'));
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="rounded-xl p-6 sm:p-8">
      {/* Language Toggle — top right */}
      <div className="flex justify-end mb-5">
        <LanguageToggle />
      </div>

      {/* Title Section */}
      <div className="mb-7">
        <h2 className="text-2xl font-bold text-slate-800 tracking-tight">
          {t('title')}
        </h2>
        <p className="text-sm text-slate-500 mt-1">
          {t('subtitle')}
        </p>
      </div>

      {/* Error Banner — soft red pill */}
      {error && (
        <div
          className="mb-5 px-4 py-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm flex items-start gap-2 animate-[fade-in_0.3s_ease-out]"
          role="alert"
          aria-live="polite"
        >
          <svg className="w-5 h-5 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m9-.75a9 9 0 1 1-18 0 9 9 0 0 1 18 0Zm-9 3.75h.008v.008H12v-.008Z" />
          </svg>
          <span>{error}</span>
        </div>
      )}

      {/* Form */}
      <form onSubmit={handleSubmit} className="space-y-5" noValidate>
        <FormField
          id="tenant_id"
          label={t('tenantId')}
          type="text"
          value={tenantId}
          onChange={setTenantId}
          placeholder={t('tenantPlaceholder')}
          autoComplete="organization"
          required
          icon={
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 21h19.5m-18-18v18m10.5-18v18m6-13.5V21M6.75 6.75h.75m-.75 3h.75m-.75 3h.75m3-6h.75m-.75 3h.75m-.75 3h.75M6.75 21v-3.375c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125V21M3 3h12m-.75 4.5H21m-3.75 3h.008v.008h-.008v-.008Z" />
            </svg>
          }
        />

        <FormField
          id="email"
          label={t('email')}
          type="email"
          value={email}
          onChange={setEmail}
          placeholder={t('emailPlaceholder')}
          autoComplete="email"
          required
          icon={
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M21.75 6.75v10.5a2.25 2.25 0 0 1-2.25 2.25h-15a2.25 2.25 0 0 1-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0 0 19.5 4.5h-15a2.25 2.25 0 0 0-2.25 2.25m19.5 0v.243a2.25 2.25 0 0 1-1.07 1.916l-7.5 4.615a2.25 2.25 0 0 1-2.36 0L3.32 8.91a2.25 2.25 0 0 1-1.07-1.916V6.75" />
            </svg>
          }
        />

        <FormField
          id="password"
          label={t('password')}
          type="password"
          value={password}
          onChange={setPassword}
          placeholder={t('passwordPlaceholder')}
          autoComplete="current-password"
          required
          icon={
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M16.5 10.5V6.75a4.5 4.5 0 1 0-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 0 0 2.25-2.25v-6.75a2.25 2.25 0 0 0-2.25-2.25H6.75a2.25 2.25 0 0 0-2.25 2.25v6.75a2.25 2.25 0 0 0 2.25 2.25Z" />
            </svg>
          }
        />

        {/* Submit Button — premium gradient */}
        <button
          type="submit"
          disabled={isSubmitting || isLoading}
          className="w-full py-3.5 px-4 rounded-xl font-semibold text-white
                     bg-gradient-to-r from-blue-600 to-indigo-600
                     hover:from-blue-700 hover:to-indigo-700
                     hover:shadow-lg hover:shadow-blue-500/25
                     hover:-translate-y-0.5
                     active:translate-y-0
                     disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:translate-y-0 disabled:hover:shadow-none
                     transition-all duration-300 ease-out
                     focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
                     text-sm tracking-wide"
          aria-busy={isSubmitting}
        >
          {isSubmitting ? (
            <span className="flex items-center justify-center gap-2">
              <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              {t('submitting')}
            </span>
          ) : (
            t('submit')
          )}
        </button>
      </form>

      {/* Footer */}
      <div className="mt-7 text-center">
        <a
          href="#"
          className="text-sm font-medium text-slate-400 hover:text-blue-600 transition-colors duration-200"
        >
          {t('forgotPassword')}
        </a>
      </div>
    </div>
  );
}
