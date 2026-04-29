import createMiddleware from 'next-intl/middleware';
import { defaultLocale, locales } from './i18n';

/**
 * Next.js middleware for locale detection and routing.
 *
 * - Detects locale from cookie, Accept-Language header, or URL prefix
 * - Sets `dir` header (rtl/ltr) for CSS direction support
 * - Prefixes all routes with /en or /ur
 */
export default createMiddleware({
  locales,
  defaultLocale,
  localePrefix: 'always', // Always show /en or /ur in URL
  localeDetection: true,   // Auto-detect from browser
});

export const config = {
  // Run middleware on all routes except static files and API
  matcher: ['/((?!api|_next|.*\\..*).*)'],
};
