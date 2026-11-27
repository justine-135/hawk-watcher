# 12: Web demo — production build (single-command startup)

**What to build:** One command starts the whole demo with no separate frontend process or network calls beyond the local server.

**Blocked by:** 11 (evidence panel, controls, and animations)

**Status:** done

- [ ] `vite build` outputs the compiled frontend to `frontend/dist/`.
- [ ] FastAPI mounts `frontend/dist/` via `StaticFiles` and serves `index.html` for all non-API routes (catch-all route after the API router).
- [ ] Single start command: `uvicorn server:app`. No separate `npm run dev` needed for the demo.
- [ ] Demo is fully functional with no outbound network calls — all assets served locally.
- [ ] Demo reaches a usable browser tab in under 5 seconds from cold start.
- [ ] `README.md` (or existing docs) updated with the one-line start command and any `npm install` / `pip install` prerequisites.
