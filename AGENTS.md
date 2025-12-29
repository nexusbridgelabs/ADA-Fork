# Repository Guidelines

## Project Structure & Module Organization
- `backend/`: FastAPI + Socket.IO backend; `server.py` exposes REST endpoints for business projects, `project_manager.py` manages project data, `business_agent.py` wraps project ops, `ada.py` handles Gemini voice + tool routing (business-focused).
- `src/`: React UI (Vite) with `App.jsx` for the business project console (projects, tasks, resources, journal); `public/` holds static assets; `electron/main.js` starts the Python backend.
- `tests/`: Pytest suite for business tools (`test_project_manager_business.py`, `test_ada_tools.py`); legacy hardware/CAD tests removed.
- `.env` (create locally) stores secrets; `projects/` holds generated project data and should stay untracked.

## Build, Test, and Development Commands
- Install deps: `conda create -n ada_v2 python=3.11 && conda activate ada_v2 && pip install -r requirements.txt`; `npm install`.
- One-terminal run (starts backend automatically): `npm run dev`.
- Two-terminal dev: Terminal A `python backend/server.py`; Terminal B `npm run dev`.
- Package frontend for production: `npm run build`; launch packaged app: `npm start`.
- Quick project-management smoke: start backend (`python backend/server.py`), open UI, create a project, add tasks/resources, and confirm dashboard updates.

## Coding Style & Naming Conventions
- Python: PEP 8, 4-space indents, snake_case for functions/vars, PascalCase for classes, prefer type hints on public functions. Keep business logic in `business_agent.py`/`project_manager.py`; keep FastAPI route handlers thin.
- React/JS: Functional components in PascalCase; favor Tailwind utility classes; keep API helpers colocated with feature components (`App.jsx` currently centralizes state).
- Naming: tests mirror module names (`test_project_manager_business.py`), assets and projects use lowercase-with-dashes, environment keys uppercase with underscores.

## Testing Guidelines
- Run all tests: `pytest`. Targeted: `pytest tests/test_project_manager_business.py -k task`.
- Tests live under `tests/` and follow `test_*.py`; keep fixtures light and avoid networked dependencies.
- Prefer pure functions in the project manager/business agent; mock external repos or file I/O when needed.

## Commit & Pull Request Guidelines
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`); keep them imperative and scoped.
- PRs should include: purpose summary, user impact, commands run (e.g., `pytest`, `npm run build`), and screenshots/gifs for UI changes.
- Link issues when applicable, call out new config keys or files needing secrets, and note any breaking changes or manual steps.

## Security & Configuration Tips
- Keep `.env` (e.g., `GEMINI_API_KEY`) out of git; rotate keys if shared.
- Avoid committing generated `projects/` outputs or any linked repo credentials; scrub logs before sharing traces.
- Review `settings.json` tool permissions for file writes; project data lives locally under `projects/` and should remain untracked.
