import { notFound } from 'next/navigation';
import { getRequestConfig } from 'next-intl/server';

// Locales supported by ASMS
export const locales = ['en', 'ur'] as const;
export type Locale = (typeof locales)[number];

// Default locale for users without preference
export const defaultLocale: Locale = 'en';

/**
 * next-intl configuration.
 *
 * - Loads messages from /messages/{locale}.json
 * - Uses the locale from the URL [locale] segment
 * - Falls back to 'en' if an unknown locale is requested
 */
export default getRequestConfig(async ({ locale }) => {
  // Validate locale
  if (!locales.includes(locale as Locale)) {
    notFound();
  }

  return {
    messages: (await import(`../messages/${locale}.json`)).default,
  };
});
