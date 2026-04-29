---
id: 0008
title: implement-asms-frontend-i18n-auth-login
stage: green
date: 2026-04-04
surface: agent
model: qwen-code
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.implement
labels: ["implementation","frontend","i18n","rtl","auth","login","nextjs"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - frontend/messages/en.json
  - frontend/messages/ur.json
  - frontend/src/i18n.ts
  - frontend/middleware.ts
  - frontend/next.config.mjs
  - frontend/tsconfig.json
  - frontend/src/app/globals.css
  - frontend/src/app/[locale]/layout.tsx
  - frontend/src/app/[locale]/page.tsx
  - frontend/src/app/[locale]/login/page.tsx
  - frontend/src/app/[locale]/generateStaticParams.ts
  - frontend/src/lib/api.ts
  - frontend/src/providers/AuthProvider.tsx
  - frontend/src/components/login/LoginFormClient.tsx
  - frontend/src/components/login/LanguageToggle.tsx
  - frontend/src/components/login/FormField.tsx
  - frontend/src/components/login/index.ts
tests:
  - null
---

## Prompt

/sp.implement  # 🟢 LEAD ARCHITECT APPROVAL & CONTEXT SWITCH TO FRONTEND

Flawless execution, Qwen. The Backend Tool Registry, the HITL approval gates, and the robust SQL sanitization patterns are fully approved. The backend foundation is officially locked.

**Architectural Decision:**
We are now executing a hard context switch to the Frontend (Next.js). Do not modify backend files unless absolutely necessary for integration.

**Action Required:**
Begin execution of the Next.js Frontend Foundation. We are strictly focusing on the UI Shell, Localization, and Auth. Do NOT build the Attendance or Dashboard UIs yet.

1. **Bilingual & RTL Foundation:** Implement `next-intl` (or your chosen i18n library) for English (LTR) and Urdu (RTL) routing. Configure TailwindCSS to dynamically support strict Right-to-Left layouts when the Urdu locale is active.
2. **Authentication State:** Set up the global state (e.g., Zustand or React Context) to manage the JWT token, the `tenant_id`, and the user's `role`. 
3. **The Login Shell:** Build a sleek, mobile-first Login Component. It must support language toggling (EN/UR) natively and route the user based on their RBAC role upon successful login.

Halt and present a summary of the Next.js routing structure, the i18n configuration, and the Login component before we move to the Offline PWA syncing logic.

## Response snapshot

Built complete Next.js frontend foundation: next-intl i18n with EN/UR locales and RTL support, React Context auth state management with JWT/tenant/role persistence, and mobile-first Login component with language toggle. Production build passes successfully.

## Outcome

- ✅ Impact: Frontend supports bilingual EN/UR with RTL layout switching, JWT auth with localStorage persistence, role-based dashboard routing, and clean component architecture.
- 🧪 Tests: No tests yet (TDD in next phase)
- 📁 Files: 17 files created/modified across frontend
- 🔁 Next prompts: Offline PWA sync logic (IndexedDB, service worker, attendance UI)
- 🧠 Reflection: Used CSS logical properties (margin-inline, padding-inline) and dir="rtl" on <html> for native RTL support — no Tailwind needed. next-intl middleware handles locale detection from URL, cookie, and Accept-Language header.

## Evaluation notes (flywheel)

- Failure modes observed: Import path resolution between middleware (root) and i18n.ts (src/); unused ESLint vars; TypeScript null safety on usePathname
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: Phase 3 — IndexedDB offline queue, attendance marker UI, background sync service worker
