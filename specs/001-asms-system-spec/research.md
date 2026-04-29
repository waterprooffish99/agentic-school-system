# Research: ASMS Core System Foundation

**Feature**: 001-asms-system-spec (ASMS Core System Foundation)
**Date**: 2026-04-03
**Research Phase**: Phase 0

---

## Research Topic 1: Offline-First PWA Architecture

### Question
How to implement robust offline-first Progressive Web App with conflict-free data synchronization?

### Decision
Use **Dexie.js** for IndexedDB wrapper with **Yjs CRDT** support for conflict resolution.

### Rationale
- **Dexie.js**: Mature TypeScript-first IndexedDB API with Promise support, excellent performance on mobile devices
- **Yjs**: Efficient CRDT implementation with good ecosystem integration, handles multi-user concurrent edits
- **Combination**: Provides robust offline-first experience with automatic conflict-free sync when reconnected

### Evidence
- Dexie.js has 15k+ GitHub stars, active maintenance, TypeScript support
- Yjs powers collaborative editing in major apps (Notion, Figma)
- Both work well in PWA/service worker contexts

### Alternatives Considered
| Option | Pros | Cons |
|--------|------|------|
| PouchDB/CouchDB | Built-in sync | Heavier footprint, complex setup |
| Firebase Firestore | Great sync features | Vendor lock-in, less offline control |
| LocalForage + manual sync | Simple, lightweight | No conflict resolution, manual handling |
| **Dexie.js + Yjs (CHOSEN)** | Lightweight, TS support, CRDT | Slightly more setup complexity |

---

## Research Topic 2: Multi-Agent Orchestration Pattern

### Question
What architecture pattern best supports AI agents with Human-in-the-Loop (HITL) verification?

### Decision
**Supervisor-Worker model** with function calling via Skills API

### Rationale
- Clear separation: Supervisor routes tasks, workers execute specific skills
- HITL integration: Supervisor can require human approval before executing critical skills
- Scalability: Easy to add new specialized sub-agents
- Industry standard: Matches patterns used by LangChain, CrewAI, and enterprise systems

### Agent Hierarchy
```
Supervisor Agent (Principal/Admin)
├── Data Analyst Sub-agent (queries, analytics)
├── Anomaly Detection Sub-agent (cron-based monitoring)
└── Worker Agents (execute specific skills)
```

### Alternatives Considered
| Option | Pros | Cons |
|--------|------|------|
| Single monolithic agent | Simple to start | Hard to maintain, no clear oversight |
| Peer-to-peer agents | Distributed | Complex coordination, no HITL point |
| Hierarchical agents | Good structure | Overly complex for initial implementation |
| **Supervisor-Worker (CHOSEN)** | Clear HITL, scalable, standard | Requires careful skill design |

---

## Research Topic 3: Bilingual i18n with RTL Support

### Question
How to implement seamless English/Urdu switching with proper RTL layout?

### Decision
**react-i18next** with **rtl-detect** plugin and CSS logical properties

### Rationale
- **react-i18next**: Comprehensive i18n solution with React hooks, plurals, formatting
- **rtl-detect**: Automatic RTL detection based on locale
- **CSS logical properties**: `margin-inline-start`, `padding-inline-end` for automatic RTL flipping

### Implementation Strategy
```typescript
// i18n configuration
const resources = {
  en: { translation: enTranslations },
  ur: { translation: urTranslations }
};

// RTL detection
const isRTL = locale === 'ur';
document.dir = isRTL ? 'rtl' : 'ltr';
```

### Alternatives Considered
| Option | Pros | Cons |
|--------|------|------|
| Custom i18n solution | Full control | High development cost |
| react-intl | Standard format | Less RTL support |
| **react-i18next (CHOSEN)** | Mature, RTL-aware, hooks | Configuration complexity |

---

## Research Topic 4: CRDT for Attendance Sync

### Question
How to handle conflicting attendance edits from multiple users offline?

### Decision
**Yjs CRDT** with last-write-wins fallback for simple cases

### Rationale
- **CRDT (Conflict-free Replicated Data Types)**: Mathematical guarantee of convergence without merge conflicts
- **Yjs**: Battle-tested, performant, integrates well with IndexedDB
- **Hybrid approach**: Use CRDT for complex edits (attendance changes), simple vector clocks for basic records

### Sync Strategy
1. Local edits stored with vector clock timestamp
2. On reconnect, sync engine compares vector clocks
3. Yjs CRDT resolves conflicts automatically
4. Human review for high-stakes conflicts (financial, disciplinary)

### Alternatives Considered
| Option | Pros | Cons |
|--------|------|------|
| Last-write-wins only | Simple | Data loss on conflicts |
| Operational Transform | Good for text | Complex for structured data |
| **Yjs CRDT (CHOSEN)** | Automatic resolution, proven | Slightly larger bundle size |

---

## Research Topic 5: AI Agent Cost Optimization

### Question
How to prevent infinite loops and minimize LLM token costs?

### Decision
- **Rate limiting** per agent execution
- **Token budget** tracking with alerts
- **Loop detection** via execution history
- **Fallback to deterministic skills** when LLM uncertain

### Implementation Strategy
```python
# Agent execution with safety checks
async def execute_agent(task, max_tokens=1000, max_iterations=5):
    token_count = 0
    for i in range(max_iterations):
        result = await agent.execute(task)
        token_count += result.tokens_used
        if token_count > max_tokens:
            raise TokenBudgetExceeded()
        if detect_loop(execution_history):
            raise InfiniteLoopDetected()
        if result.confidence < 0.7:
            return await deterministic_skill_fallback(task)
    return result
```

### Monitoring
- Track token usage per agent/tenant
- Alert on abnormal patterns
- Cost attribution by feature

---

## Summary

All research questions resolved with clear technical decisions:

1. ✅ **Offline-first PWA**: Dexie.js + Yjs CRDT
2. ✅ **Multi-agent orchestration**: Supervisor-Worker model
3. ✅ **Bilingual i18n**: react-i18next with RTL support
4. ✅ **Offline sync**: Yjs CRDT with hybrid approach
5. ✅ **Cost optimization**: Rate limiting, token budgets, loop detection

**Ready for Phase 1: Design & Contracts**
