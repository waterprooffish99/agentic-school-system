---
id: 0012
title: wire-frontend-chat-to-ai-supervisor
stage: green
date: 2026-04-04
surface: agent
model: qwen-code
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.implement
labels: ["implementation","chat-wiring","seeder","integration","final-wiring"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - frontend/src/components/chat/AIMentorChat.tsx
  - backend/scripts/seed_db.py
tests:
  - null
---

## Prompt

/sp.implement # 🟢 LEAD ARCHITECT APPROVAL & THE FINAL WIRING

Brilliant work, Qwen. The Supervisor Agent loop, the strict bilingual system prompts, and the tool-binding architecture are fully approved. 

**Note on Housekeeping:** I see you placed the actual agent code inside `backend/src/agents/`, which is correct. I will delete the empty `agents/` and `skills/` scaffolding folders at the root.

**Action Required:**
We are now bridging the UI and the AI. Execute the final wiring and data seeding so we can test the Agentic Orchestration.

1. **Wire the Frontend Chat:**
   - Update `src/components/chat/AIMentorChat.tsx`.
   - Remove the `setTimeout` mock logic. 
   - Wire the input to send a `POST` request to our backend `api.post('/v1/chat', { message })`.
   - Ensure the JWT token (containing the `tenant_id` and `role`) is correctly passed in the headers so the backend Supervisor knows exactly who it is talking to.
   - Handle the loading state (the 3 bouncing dots) while waiting for the Gemini/Backend response.

2. **The Database Seeder (Test Data):**
   - Create a standalone Python script `backend/scripts/seed_db.py`.
   - Using `uv`, this script should inject a test `Tenant`, a `Principal` user, a `Teacher` user, a `Parent` user, and a few `Student` records with recent `AttendanceRecords`.
   - This gives the Supervisor Agent actual data to query when we ask it questions!

Halt and present the updated Next.js Chat component logic and confirm the seeder script is ready.

## Response snapshot

Wired frontend AI chat to real /v1/chat API endpoint with JWT auth and conversation history. Created comprehensive DB seeder script that generates tenant, 4 users (Principal/Teacher/Parent/Accountant), 5 students, 35 attendance records, and a pending transaction. Production build passes.

## Outcome

- ✅ Impact: AI Chat widget now sends real requests to the Supervisor Agent with full conversation history, JWT auth headers, and bilingual locale support. DB seeder creates realistic test data for agent queries.
- 🧪 Tests: No tests yet (TDD in next phase)
- 📁 Files: 2 files created/modified
- 🔁 Next prompts: Run seeder, start backend + frontend, test end-to-end AI chat flow
- 🧠 Reflection: Used messagesRef to avoid stale closure in useCallback. api() helper auto-attaches JWT + X-Tenant-ID headers. Seeder is idempotent — skips existing records.

## Evaluation notes (flywheel)

- Failure modes observed: ESLint unused catch param
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: End-to-end testing of AI chat with real Gemini responses
