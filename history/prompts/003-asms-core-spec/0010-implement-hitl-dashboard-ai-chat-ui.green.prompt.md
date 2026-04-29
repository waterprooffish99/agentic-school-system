---
id: 0010
title: implement-hitl-dashboard-ai-chat-ui
stage: green
date: 2026-04-04
surface: agent
model: qwen-code
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.implement
labels: ["implementation","hittl","dashboard","ai-chat","ui-ux","bilingual"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - frontend/src/components/hitl/HITLDashboard.tsx
  - frontend/src/components/chat/AIMentorChat.tsx
  - frontend/src/components/dashboard/DashboardLayout.tsx
  - frontend/src/app/[locale]/dashboard/principal/page.tsx
  - frontend/src/app/[locale]/dashboard/teacher/attendance/page.tsx
  - specs/003-asms-core-spec/tasks.md
tests:
  - null
---

## Prompt

/sp.implement # 🟢 LEAD ARCHITECT APPROVAL & TRANSITION TO HITL / AI UI

Exceptional work, Qwen. The Offline-First architecture is robust, and the UI/UX perfectly matches the educational, hyper-simple directive. The Next.js frontend is shaping up beautifully.

**Architectural Decision:**
Before we integrate the LLM routing logic (Phase 3 Backend), we must finish the final frontend shells required for the AI to interact with humans safely. 

**Action Required:**
Execute the Frontend portion of **Task Group 6 (HITL Dashboard)** and the UI portion of **Task Group 7 (Agent Chat Interface)**.

1. **The Principal's HITL Dashboard (Pending Approvals UI):**
   - Build a clean, modern dashboard screen for the Principal role.
   - It must fetch from `GET /v1/finance/transactions` (filtered by `PendingApproval`).
   - UI Design: Use a "Card" layout. Each card shows the pending action (e.g., "Late Fee Waiver", "Grade Change"), who proposed it (could be the AI or a Teacher), and large, friendly "Approve" (emerald) and "Reject" (rose) buttons. 
2. **The AI Mentor Chat UI Shell (Bilingual):**
   - Build a floating or slide-out Chat Widget that is accessible from any dashboard.
   - **UI/UX Directive Enforcement:** Do NOT make it look like ChatGPT. Make it look like a friendly academic messaging app. Use the "Sparkles" or "Graduation Cap" icon. Use soft, warm bubbles. 
   - It must support typing in English or Urdu, switching the text direction (RTL) inside the input box seamlessly.
   - *Mock the send/receive state for now.* We just need the UI component built perfectly before we wire it to the actual LLM Supervisor Agent.

Halt and present a summary of the HITL Dashboard structure and the AI Chat UI component layout.

## Response snapshot

Built HITL approval dashboard with card-based pending transaction UI and bilingual AI Mentor Chat widget with Sparkles icon, warm gradient bubbles, RTL support, and mock send/receive. Production build passes. Both components wrapped in DashboardLayout for universal availability.

## Outcome

- ✅ Impact: Principals can approve/reject financial transactions with 1-click cards. AI Mentor Chat is accessible from every dashboard page with bilingual EN/UR support, quick suggestions, and education-centric design (Sparkles icon, not robot).
- 🧪 Tests: No tests yet (TDD in next phase)
- 📁 Files: 5 files created/modified
- 🔁 Next prompts: Wire AI Chat to Supervisor Agent endpoint, or continue with remaining backend skills
- 🧠 Reflection: DashboardLayout wraps every dashboard page with the floating chat widget. Chat uses mock setTimeout responses for now — will swap to real API call when Supervisor Agent is ready. HITL dashboard calls real backend endpoints.

## Evaluation notes (flywheel)

- Failure modes observed: Unused Bot import from lucide-react
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: Supervisor Agent integration with AI Chat widget
