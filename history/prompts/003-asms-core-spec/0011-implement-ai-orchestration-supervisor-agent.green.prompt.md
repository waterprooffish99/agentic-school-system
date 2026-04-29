---
id: 0011
title: implement-ai-orchestration-supervisor-agent
stage: green
date: 2026-04-04
surface: agent
model: qwen-code
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.implement
labels: ["implementation","ai","llm","supervisor","agent","gemini","tool-calling","chat"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - backend/src/core/llm.py
  - backend/src/skills/tool_binder.py
  - backend/src/agents/supervisor.py
  - backend/src/api/v1/chat.py
  - backend/src/main.py
  - backend/pyproject.toml
  - specs/003-asms-core-spec/tasks.md
tests:
  - null
---

## Prompt

/sp.implement # 🟢 LEAD ARCHITECT APPROVAL & INITIATING PHASE 3 (INTELLIGENCE AWAKENING)

Outstanding work, Qwen. The HITL Dashboard and Chat UI are approved. The UI/UX matches the directive perfectly.

**Architectural Correction & Next Steps:**
We are now executing a hard context switch back to the Backend. It is time to populate the `agents/` and `skills/` directories and replace the mocked frontend chat with real LLM responses.

**Action Required:**
Execute the foundational AI setup for **Task Group 7 (Agent Orchestration Layer)**.

1. **LLM Client Setup:** Inside `backend/src/core/`, implement the LLM provider client wrapper (use the official Google GenAI SDK for Gemini or OpenAI SDK if using OpenRouter). Ensure it pulls the API key securely from our Fail-Fast `.env` config.
2. **The Tool/Skill Binder:** Inside `backend/src/skills/`, write the exact Python wrappers that expose our existing REST APIs (like `query_database` or `create_transaction`) as Native LLM Tools (Function Calling/Tool Calling format). 
3. **The Supervisor Agent:** Inside `backend/src/agents/`, create `supervisor.py`. This is our main router. 
   - It must receive the chat text and the user's `tenant_id` and `role`.
   - It must include a robust System Prompt enforcing its persona as a "Bilingual Academic Mentor."
   - It must have access to the bounded Tools/Skills created in step 2.
4. **The Chat WebSocket/API:** Create the backend endpoint `POST /v1/chat` that the Next.js Chat UI will call to communicate with the Supervisor Agent.

Halt and present the Supervisor Agent's System Prompt and the structure of how you mapped the Python tools to the LLM's function calling abilities.

## Response snapshot

Built complete AI orchestration layer: Google GenAI SDK client, Tool/Skill Binder mapping 4 tools to Gemini function-calling, Supervisor Agent with bilingual system prompts and tool execution loop, and POST /v1/chat endpoint. All imports verified.

## Outcome

- ✅ Impact: Supervisor Agent receives user messages, routes to Gemini with tool definitions, executes tool calls (query_database, get_attendance, list_students, create_transaction), feeds results back to LLM, and returns final natural language response. Bilingual EN/UR system prompts. Graceful degradation when API unavailable.
- 🧪 Tests: No tests yet (TDD in next phase)
- 📁 Files: 6 files created/modified
- 🔁 Next prompts: Wire frontend chat to real /v1/chat API, add Data Analyst subagent
- 🧠 Reflection: Tool binder separates tool schema (for Gemini) from handler (Python execution). Supervisor loops up to 5 times for multi-tool reasoning. System prompt enforces safety rules — no fabrication, no direct writes, bilingual responses.

## Evaluation notes (flywheel)

- Failure modes observed: None — clean imports
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: Frontend chat integration with real AI endpoint
