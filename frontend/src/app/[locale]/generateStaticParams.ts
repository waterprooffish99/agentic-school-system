import { locales } from '@/i18n';

/**
 * Generate static params for all supported locales.
 * This ensures /en and /ur are pre-rendered at build time.
 */
export function generateStaticParams() {
  return locales.map((locale) => ({ locale }));
}
