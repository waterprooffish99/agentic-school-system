---
id: 0009
title: implement-asms-offline-attendance-pwa
stage: green
date: 2026-04-04
surface: agent
model: qwen-code
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.implement
labels: ["implementation","offline","indexeddb","pwa","attendance","sync","ui-ux"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - frontend/src/lib/offline-db.ts
  - frontend/src/lib/sync-service.ts
  - frontend/src/components/attendance/AttendanceMarker.tsx
  - frontend/src/app/[locale]/dashboard/teacher/attendance/page.tsx
  - frontend/src/app/globals.css
  - frontend/package.json
  - specs/003-asms-core-spec/tasks.md
tests:
  - null
---

## Prompt

/sp.implement # 🟢 LEAD ARCHITECT APPROVAL & UI/UX DIRECTIVE INJECTION

Flawless work, Qwen. The Next.js routing, bilingual middleware, and Auth state management are officially approved. 

**🚨 NEW ARCHITECTURAL DIRECTIVE: UI/UX STANDARDS 🚨**
Before we build the core application screens, you must strictly adopt the following UI/UX design philosophy:
1. **Theme & Vibe:** The ASMS must be hyper-modern, attractive, and colorful. Use an "Educational/Academic" theme (e.g., soft blues, warm yellows, greens) rather than a cold, corporate SaaS theme.
2. **AI Personification:** Do NOT use traditional "robot" or "gear" icons for the AI features. Use education-centric icons (like a glowing book, a graduation cap, an owl, or a spark/star) to represent the AI Assistant. It must feel like a friendly, expert academic mentor, not a machine.
3. **Hyper-Simplicity:** Operations must be foolproof. Follow Constitution Rule 1.1 (Simplicity First). Use large tap targets for mobile, clear typography, and avoid cluttered dashboards.

**Action Required:**
Execute the Frontend portion of **Task Group 5: Offline-First Architecture (Attendance)**.

1. **Local Storage Logic:** Implement IndexedDB (using a wrapper like `idb` or `dexie`) to store local attendance records.
2. **The Service Worker:** Configure the `next-pwa` service worker to handle background sync. It must detect when the device comes back online and flush the IndexedDB queue to our backend `/v1/attendance/sync` API.
3. **The Mobile-First Attendance UI:** Build the Teacher's Attendance marking screen. 
   - *Design constraints:* It must follow our new UI/UX Directive. Use a colorful, modern list view. It must clearly show "Offline Mode" vs "Online Mode" with a friendly indicator. It should require no more than 1 or 2 taps per student to mark Present/Absent.

Halt and present a summary of the IndexedDB schema, the Sync logic, and the UI Component structure for review.

## Response snapshot

Built complete offline-first attendance system: Dexie IndexedDB store, background sync service with online fallback, and a colorful mobile-first AttendanceMarker UI with 1-tap status cycling, live offline indicator, and animated progress bar. Production build passes.

## Outcome

- ✅ Impact: Teachers can mark attendance fully offline — records persist in IndexedDB, auto-sync when back online. UI follows educational theme with color-coded status badges, large tap targets, and Sparkles icon for AI assistant presence.
- 🧪 Tests: No tests yet (TDD in next phase)
- 📁 Files: 7 files created/modified
- 🔁 Next prompts: Teacher dashboard shell, student list, or continue with Phase 4 (query_database skill frontend integration)
- 🧠 Reflection: Used Dexie instead of raw IndexedDB for clean typed API. Sync service has dual trigger: Background Sync API + window.online fallback. UI uses clsx for conditional Tailwind classes — all status colors are explicit (no dynamic string parsing).

## Evaluation notes (flywheel)

- Failure modes observed: Dexie bulkPut type mismatch (fixed with bulkUpdate); TypeScript ServiceWorkerRegistration.sync typing; unused ESLint vars
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: Phase 4 — Teacher dashboard shell with class/section selector and student management
