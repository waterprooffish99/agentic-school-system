'use client';

import { AIMentorChat } from '@/components/chat/AIMentorChat';
import { PrincipalSidebar } from '@/components/dashboard/PrincipalSidebar';
import { PrincipalTopBar } from '@/components/dashboard/PrincipalTopBar';

/**
 * DashboardLayout — wraps all dashboard pages.
 *
 * Provides:
 * - Persistent left-hand sidebar navigation
 * - Top status bar with user info and notifications
 * - Floating AI Mentor Chat widget
 */
export function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-slate-50">
      {/* Sidebar */}
      <PrincipalSidebar />

      {/* Main Content Area */}
      <div className="ml-64 xl:ml-64 transition-all duration-300">
        {/* Top Bar */}
        <PrincipalTopBar />

        {/* Page Content */}
        <main className="px-6 py-6">
          <div className="max-w-[1600px] mx-auto">
            {children}
          </div>
        </main>
      </div>

      {/* Floating AI Chat Widget */}
      <AIMentorChat />
    </div>
  );
}

export default DashboardLayout;
