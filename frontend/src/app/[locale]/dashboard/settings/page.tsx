'use client';

import { useState } from 'react';
import { clsx } from 'clsx';
import {
  Settings,
  User,
  Bell,
  Shield,
  Palette,
  Database,
  LogOut,
  Save,
  CheckCircle2,
} from 'lucide-react';
import { DashboardLayout } from '@/components/dashboard/DashboardLayout';
import { useParams, useRouter } from 'next/navigation';
import { useAuth } from '@/providers/AuthProvider';

type PreferredLanguage = 'en' | 'ur';

function LanguageSwitcher({ currentLocale, onLanguageChange }: {
  currentLocale: string;
  onLanguageChange: (locale: PreferredLanguage) => void;
}) {
  return (
    <div className="flex bg-slate-100 rounded-xl p-1">
      <button
        onClick={() => onLanguageChange('en')}
        className={clsx(
          "px-3 py-1.5 rounded-lg text-sm font-medium transition-colors",
          currentLocale === 'en' ? "bg-white shadow-sm text-violet-700" : "text-slate-600 hover:text-violet-700"
        )}
      >
        English
      </button>
      <button
        onClick={() => onLanguageChange('ur')}
        className={clsx(
          "px-3 py-1.5 rounded-lg text-sm font-medium transition-colors",
          currentLocale === 'ur' ? "bg-white shadow-sm text-violet-700" : "text-slate-600 hover:text-violet-700"
        )}
      >
        اردو
      </button>
    </div>
  );
}

// ── Page ─────────────────────────────────────────────────────────────────

export default function SettingsPage() {
  const params = useParams();
  const router = useRouter();
  const locale = (params?.locale as string) || 'en';
  const { user, logout } = useAuth();

  const [saved, setSaved] = useState(false);
  const [notifications, setNotifications] = useState(true);
  const [autoSync, setAutoSync] = useState(true);
  const [theme, setTheme] = useState('light');

  const handleLanguageChange = (newLocale: PreferredLanguage) => {
    router.replace(`/${newLocale}/dashboard/settings`);
  };

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const sections = [
    {
      id: 'profile',
      icon: User,
      title: locale === 'ur' ? 'پروفائل' : 'Profile',
      color: 'from-sky-500 to-blue-600',
      content: (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              {locale === 'ur' ? 'ای میل' : 'Email'}
            </label>
            <input
              type="text"
              value={user?.email || 'principal@alphatest.edu'}
              readOnly
              className="w-full px-3 py-2.5 rounded-xl border border-slate-200 text-sm bg-slate-50 text-slate-600"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              {locale === 'ur' ? 'کردار' : 'Role'}
            </label>
            <input
              type="text"
              value={user?.role || 'Principal'}
              readOnly
              className="w-full px-3 py-2.5 rounded-xl border border-slate-200 text-sm bg-slate-50 text-slate-600"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              {locale === 'ur' ? 'ٹیننٹ' : 'Tenant'}
            </label>
            <input
              type="text"
              value={user?.tenantId || 'school-alpha-test'}
              readOnly
              className="w-full px-3 py-2.5 rounded-xl border border-slate-200 text-sm bg-slate-50 text-slate-600"
            />
          </div>
        </div>
      ),
    },
    {
      id: 'preferences',
      icon: Palette,
      title: locale === 'ur' ? 'ترجیحات' : 'Preferences',
      color: 'from-violet-500 to-purple-600',
      content: (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-700">
                {locale === 'ur' ? 'تھیم' : 'Theme'}
              </p>
              <p className="text-xs text-slate-400">
                {locale === 'ur' ? 'اپنی ظاہری شکل منتخب کریں' : 'Choose your appearance'}
              </p>
            </div>
            <select
              value={theme}
              onChange={(e) => setTheme(e.target.value)}
              className="px-3 py-2 rounded-xl border border-slate-200 text-sm bg-white"
            >
              <option value="light">Light</option>
              <option value="dark">Dark</option>
              <option value="system">System</option>
            </select>
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-700">
                {locale === 'ur' ? 'زبان' : 'Language'}
              </p>
              <p className="text-xs text-slate-400">
                {locale === 'ur' ? 'ڈیش بورڈ کی زبان' : 'Dashboard language'}
              </p>
            </div>
            <LanguageSwitcher
              currentLocale={locale}
              onLanguageChange={handleLanguageChange}
            />
          </div>
        </div>
      ),
    },
    {
      id: 'notifications',
      icon: Bell,
      title: locale === 'ur' ? 'اطلاعات' : 'Notifications',
      color: 'from-amber-500 to-orange-600',
      content: (
        <div className="space-y-4">
          <ToggleRow
            label={locale === 'ur' ? 'پش اطلاعات' : 'Push notifications'}
            desc={locale === 'ur' ? 'حاضری اور فیس کی اطلاعات' : 'Attendance and fee alerts'}
            checked={notifications}
            onChange={setNotifications}
          />
          <ToggleRow
            label={locale === 'ur' ? 'خودکار مطابقت' : 'Auto sync'}
            desc={locale === 'ur' ? 'آف لائن ڈیٹا خودکار مطابقت' : 'Sync offline data automatically'}
            checked={autoSync}
            onChange={setAutoSync}
          />
        </div>
      ),
    },
    {
      id: 'security',
      icon: Shield,
      title: locale === 'ur' ? 'سیکیورٹی' : 'Security',
      color: 'from-emerald-500 to-green-600',
      content: (
        <div className="space-y-4">
          <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-100">
            <div className="flex items-center gap-2">
              <Shield className="w-4 h-4 text-emerald-600" />
              <p className="text-sm font-medium text-emerald-700">
                {locale === 'ur' ? 'سیکیورٹی کی سطح: اعلیٰ' : 'Security Level: High'}
              </p>
            </div>
            <p className="text-xs text-emerald-600 mt-1">
              {locale === 'ur' ? 'JWT تصدیق فعال ہے' : 'JWT authentication active'}
            </p>
          </div>
          <button
            onClick={logout}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl border-2 border-rose-200 text-rose-600 text-sm font-medium hover:bg-rose-50 transition-colors w-full justify-center"
          >
            <LogOut className="w-4 h-4" />
            {locale === 'ur' ? 'لاگ آؤٹ' : 'Sign out'}
          </button>
        </div>
      ),
    },
    {
      id: 'data',
      icon: Database,
      title: locale === 'ur' ? 'ڈیٹا' : 'Data',
      color: 'from-slate-500 to-slate-700',
      content: (
        <div className="space-y-4">
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-100">
            <p className="text-sm font-medium text-slate-700">
              {locale === 'ur' ? 'ڈیٹابیس' : 'Database'}
            </p>
            <p className="text-xs text-slate-400 mt-1">PostgreSQL — Connected</p>
          </div>
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-100">
            <p className="text-sm font-medium text-slate-700">
              {locale === 'ur' ? 'کیشے' : 'Cache'}
            </p>
            <p className="text-xs text-slate-400 mt-1">Redis — Connected</p>
          </div>
        </div>
      ),
    },
  ];

  const [activeSection, setActiveSection] = useState(sections[0].id);

  return (
    <DashboardLayout>
      <div className="space-y-6 animate-fade-in">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-11 h-11 rounded-xl bg-gradient-to-br from-slate-500 to-slate-700 shadow-sm">
              <Settings className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-slate-800">
                {locale === 'ur' ? 'ترتیبات' : 'Settings'}
              </h1>
              <p className="text-sm text-slate-500">
                {locale === 'ur' ? 'اپنے اکاؤنٹ اور سسٹم کی ترتیبات' : 'Manage your account and system preferences'}
              </p>
            </div>
          </div>
          <button
            onClick={handleSave}
            className={clsx(
              'flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-medium transition-all',
              saved
                ? 'bg-emerald-500 text-white'
                : 'bg-gradient-to-r from-violet-500 to-purple-600 text-white shadow-md hover:shadow-lg',
            )}
          >
            {saved ? (
              <>
                <CheckCircle2 className="w-4 h-4" />
                {locale === 'ur' ? 'محفوظ شدہ!' : 'Saved!'}
              </>
            ) : (
              <>
                <Save className="w-4 h-4" />
                {locale === 'ur' ? 'محفوظ کریں' : 'Save'}
              </>
            )}
          </button>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
          <div className="xl:col-span-1 space-y-2">
            {sections.map((sec) => (
              <button
                key={sec.id}
                onClick={() => setActiveSection(sec.id)}
                className={clsx(
                  'w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all text-left',
                  activeSection === sec.id
                    ? 'bg-white shadow-md border border-slate-200'
                    : 'text-slate-600 hover:bg-white/50',
                )}
              >
                <div className={clsx('flex items-center justify-center w-8 h-8 rounded-lg bg-gradient-to-br text-white', sec.color)}>
                  <sec.icon className="w-4 h-4" />
                </div>
                <span>{sec.title}</span>
              </button>
            ))}
          </div>

          <div className="xl:col-span-2">
            {sections
              .filter((s) => s.id === activeSection)
              .map((sec) => (
                <div
                  key={sec.id}
                  className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden"
                >
                  <div className={`px-5 py-4 bg-gradient-to-r ${sec.color}`}>
                    <div className="flex items-center gap-3">
                      <sec.icon className="w-5 h-5 text-white" />
                      <h3 className="font-semibold text-white">{sec.title}</h3>
                    </div>
                  </div>
                  <div className="p-5">{sec.content}</div>
                </div>
              ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

function ToggleRow({
  label,
  desc,
  checked,
  onChange,
}: {
  label: string;
  desc: string;
  checked: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm font-medium text-slate-700">{label}</p>
        <p className="text-xs text-slate-400">{desc}</p>
      </div>
      <button
        onClick={() => onChange(!checked)}
        className={clsx(
          'relative w-11 h-6 rounded-full transition-colors',
          checked ? 'bg-violet-500' : 'bg-slate-300',
        )}
      >
        <span
          className={clsx(
            'absolute top-0.5 left-0.5 w-5 h-5 rounded-full bg-white shadow-sm transition-transform',
            checked && 'translate-x-5',
          )}
        />
      </button>
    </div>
  );
}