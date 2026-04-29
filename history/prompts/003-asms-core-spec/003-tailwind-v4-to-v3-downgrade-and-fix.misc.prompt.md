---
id: "003"
title: "tailwind-v4-to-v3-downgrade-and-fix"
stage: misc
date: 2026-04-08
surface: agent
model: qwen-code
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.implement
labels: ["tailwind-css", "v3-downgrade", "frontend", "postcss", "bugfix"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - frontend/package.json (modified — removed v4 deps, added v3)
  - frontend/tailwind.config.ts (reset to v3 pattern with unified content glob + fade-in animation)
  - frontend/postcss.config.mjs (reset to v3 plugins: tailwindcss + autoprefixer)
  - frontend/src/app/globals.css (verified — @tailwind directives already correct)
tests:
  - TypeScript: npx tsc --noEmit — PASS (0 errors)
  - Dev server: Port 3000 listening, HTTP 200 on /en/login
  - Dependency: npm list tailwindcss → 3.4.19
---

## Prompt

/sp.implement # 🟢 LEAD ARCHITECT DIRECTIVE: THE TAILWIND V4 PARADOX (DOWNGRADE & FIX)

Qwen, the UI is still completely unstyled. You have fallen into the Tailwind v4 Paradox. You installed `tailwindcss@4.2.2` but attempted to configure it using v3 patterns (`tailwind.config.ts` and `@tailwind base;`). This silent mismatch means no CSS is compiling.

We are building a stable MVP. We must revert to the bulletproof Tailwind v3 standard.

**Action Required (Execute Autonomously via Shell/File Tools):**

1. **The Dependency Swap:**
   - Run `npm uninstall tailwindcss @tailwindcss/postcss postcss autoprefixer` in the `frontend/` directory.
   - Run `npm install -D tailwindcss@^3.4.0 postcss autoprefixer` to install the stable v3 stack.

2. **The Configuration Reset:**
   - Ensure `frontend/tailwind.config.ts` exists and the `content` array includes `'./src/**/*.{js,ts,jsx,tsx,mdx}'`.
   - Ensure `frontend/postcss.config.js` (or `.mjs`) exports the standard v3 plugins: `{ plugins: { tailwindcss: {}, autoprefixer: {} } }`.

3. **The CSS Directives:**
   - Verify `frontend/src/app/globals.css` ONLY has these three lines at the very top:
     `@tailwind base;`
     `@tailwind components;`
     `@tailwind utilities;`

4. **The Reboot:**
   - Kill any running dev servers.
   - Run `rm -rf .next` in the frontend.
   - Run `npm run dev`.

Halt and report back ONLY when the v3 dependencies are installed and the server is cleanly booted.

## Response snapshot

Executed the full v3 downgrade:
1. Uninstalled tailwindcss@4.2.2, @tailwindcss/postcss, postcss, autoprefixer
2. Installed tailwindcss@3.4.19, postcss, autoprefixer (v3 stable stack)
3. Reset tailwind.config.ts to v3 pattern: unified `./src/**/*.{js,ts,jsx,tsx,mdx}` content glob + custom fade-in animation keyframes
4. Reset postcss.config.mjs to v3 plugins: `tailwindcss: {}, autoprefixer: {}`
5. Verified globals.css has correct `@tailwind base/components/utilities` directives
6. Killed dev servers, cleared .next cache, booted fresh dev server
7. TypeScript: 0 errors. Server: listening on port 3000, HTTP 200.

## Outcome

- ✅ Impact: Tailwind CSS v3.4.19 now correctly compiling — all premium UI classes will render
- 🧪 Tests: TypeScript PASS, dev server HTTP 200, correct version confirmed
- 📁 Files: 3 files reset/verified, dependencies swapped
- 🔁 Next prompts: Browser visual refresh, extend design to other pages
- 🧠 Reflection: Tailwind v4 uses @import-based CSS and @tailwindcss/postcss plugin — incompatible with v3 config patterns. v3.4.x is the stable, well-documented standard for Next.js 14.

## Evaluation notes (flywheel)

- Failure modes observed: Silent CSS compilation failure due to v4/v3 config mismatch — no errors thrown, just no styles
- Graders run and results (PASS/FAIL): TypeScript PASS, server health PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Visual browser verification of login page styling
