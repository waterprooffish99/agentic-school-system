import { redirect } from 'next/navigation';

/**
 * Locale root — redirect to login by default.
 * /en → /en/login
 * /ur → /ur/login
 */
export default function LocaleRoot({
  params,
}: {
  params: { locale: string };
}) {
  redirect(`/${params.locale}/login`);
}
