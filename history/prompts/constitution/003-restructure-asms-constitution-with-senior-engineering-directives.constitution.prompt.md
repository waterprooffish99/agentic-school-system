---
id: 003
title: Restructure ASMS Constitution with Senior Engineering Directives
stage: constitution
date: 2026-04-04
surface: agent
model: gemini-2.0-pro-exp
feature: none
branch: master
user: user
command: /sp.constitution
labels: ["constitution", "principles", "engineering-directives", "uv"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md (updated)
  - .specify/templates/plan-template.md (updated)
  - .specify/templates/spec-template.md (updated)
  - .specify/templates/tasks-template.md (updated)
  - .claude/commands/sp.constitution.md (updated)
  - .gemini/commands/sp.constitution.toml (updated)
tests:
  - None (constitution update)
---

## Prompt

```text
/sp.constitution # 🧠 ASMS Constitution & Engineering Directives
> "Smart School in Your Pocket – Simple for All, Powerful for Growth"

---

## 1. Core Principles

### 1.1 Simplicity First
All interfaces must be intuitive, minimal, and require zero formal training.

### 1.2 Agentic by Design with HITL
Prioritize AI-driven actions and automated workflows. However, all critical decisions (e.g., grading, disciplinary actions, financial approvals) must require Human-in-the-Loop (HITL) verification.

### 1.3 Mobile-First & Offline Resilience
Optimized for mobile usage before desktop. Core workflows must function offline and synchronize automatically (conflict-free) once connectivity is restored.

### 1.4 Bilingual Accessibility
All user-facing content must seamlessly support English and Urdu with full RTL (Right-to-Left) UI compatibility.

---

## 2. Senior Engineering Directives ("The Pro Moves")
*Any AI Agent executing tasks on this project MUST adhere to these world-class standards:*

### 2.1 Infrastructure & Dependency Stability
- **`uv` Exclusivity:** The project is initialized with `uv`. All Python dependency management must be handled exclusively via `uv`.
- **Strict Version Pinning:** Never install `latest` or `*` dependencies. The AI must resolve and install stable, production-ready, LTS (Long Term Support) versions of all packages.

### 2.2 Proactive Agentic Design
- **Skill & Subagent Generation:** Immediately after a task is defined and before writing core application logic, the executing AI MUST proactively suggest and design the specific "Skills" (deterministic API functions) and "Subagents" required to fulfill that task.

### 2.3 Resilient Code Practices
- **Fail-Fast Validation:** On server/app startup, strictly validate all required environment variables. Do not boot if a crucial API key or DB URL is missing.
- **Idempotency:** Ensure all database seed scripts, migrations, and API webhooks can run multiple times safely without creating duplicate data or throwing unhandled exceptions.
- **Graceful Degradation:** If an external API or LLM fails, the system must catch the error, log it, and fall back to a standard manual UI workflow without crashing.
```

## Response snapshot

Restructured the ASMS constitution to version 2.0.0, introducing Senior Engineering Directives for "The Pro Moves" (uv exclusivity, strict version pinning, proactive agentic design, and resilient code practices). Combined and refined core principles for clarity and focus. Propagated updates to all dependent templates and cleaned up agent-specific references in command files.

## Outcome

- ✅ Impact: Higher engineering standards established with specific tool mandates (uv) and architectural patterns (Skill/Subagent design).
- 🧪 Tests: N/A
- 📁 Files: .specify/memory/constitution.md, .specify/templates/*.md, .claude/commands/*.md, .gemini/commands/*.toml
- 🔁 Next prompts: Use /sp.specify for feature implementation with these new standards.
- 🧠 Reflection: Version 2.0.0 provides much clearer directives for agents on how to execute implementation tasks, moving beyond just principles into concrete operational mandates.
