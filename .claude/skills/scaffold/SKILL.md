---
name: scaffold
description: Generate the initial frontend/ (React + Vite) and backend/ (Flask) project skeletons per PRD.md. Use when the user asks to scaffold, bootstrap, or set up the initial project structure for this repo.
disable-model-invocation: true
---

Read `PRD.md` at the project root first — it is the source of truth for structure, endpoints, env vars, and data model. Do not invent requirements beyond it.

## Backend (`backend/`)

- Python 3.12 + Flask, `flask-cors`, `python-dotenv`, `google-genai`, `requests`.
- Exactly two routes: `GET /api/health`, `POST /api/analyze` (PRD §4.2, §9).
- Layered so each fallback stage is isolated and independently try/except-wrapped: Gemini Vision call → 식약처 API lookup (exact match → fuzzy match) → Gemini nutrition estimate → hardcoded default (PRD §5.3 fallback chain).
- MET-based exercise duration calculation as a small pure function using the constants table in PRD §4.3 (fixed 60kg body weight, 5 exercises).
- Temp upload dir from `UPLOAD_TMP_DIR` env var; delete the file in a `finally` block no matter what.
- Load all config via `.env` + `python-dotenv` at app startup; required vars use `os.environ["KEY"]` (fail-fast), optional vars use `.get()` with the PRD §7.1 defaults.
- CORS allow-list built from `FRONTEND_ORIGIN`, no wildcard.
- Create `.env.example` (no real secrets) listing every var from PRD §7.1, and add `.env` to `.gitignore`.

## Frontend (`frontend/`)

- React + Vite, scaffolded via `npm create vite@latest`.
- Upload component (drag-and-drop + click, client-side type/size validation), loading state, and a 3-card result dashboard (food info / nutrition with source badge / exercise list) per PRD §4.1 and §8.
- `VITE_API_BASE_URL` in `frontend/.env` pointing at the backend.
- Fetch layer that calls `POST /api/analyze` as `multipart/form-data` and renders the response shape from PRD §9, including the `warnings` array and `nutrition.source` badge (`public_api` / `ai_estimated` / `default`).

## After scaffolding

Report what was created, remind the user to fill in real API keys in `backend/.env` (copied from `.env.example`), and that `CLAUDE.md`'s hard-constraints section governs any further backend changes.
