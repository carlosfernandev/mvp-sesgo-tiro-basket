# Project Status: mvp-sesgo-tiro-basket

_Last updated: 2026-10-16 (America/Bogota, UTC-5)_

## Summary

Refactor from the current `root/` + `packages/` monorepo layout to a decoupled
`frontend/` (React 18 + Vite + TS) + `backend/` (Python 3.11) structure with
Docker infrastructure, CV/DS data conventions (`data/raw`, `data/processed`),
and zero coupling of Python path resolution to the process CWD.

**Overall: roughly two thirds done.** The backend restructure (T2), the frontend
migration (F1) and the data cleanup (F2) are complete and verified. Remaining
work is the Docker infra + documentation (F3/F4), full verification (F5), and
closing the receipt-driven-development (RDD) review of the T2 candidate, which
is at 3 of 4 lenses captured (`review-readability` blocked).

## Branch and commits

- Branch: `multiple-video-detector` (branched from `b914c5d`).
- `a031737` — preserve prior uncommitted work as its own commit.
- `c698fda` — `refactor(backend): move Python code into backend/ src layout` (T2).
- `04d7178` — `refactor(frontend): move web app out of packages/ and drive the dev proxy from env` (F1).
- `8f8c55b` — `chore(data): move analysis payloads into data/raw and data/processed` (F2).
- Working tree: only `?? .atl/` remains untracked.

## Test status

```
.venv/bin/python -m unittest discover -s backend/tests -t backend -p "test_*.py"
```

Result: **100 tests, OK** (71 core + 13 API + 16 keypoints).

## Done and verified

- **Fase 1 Modularización (Keypoints & Dataset View).**
  - Backend: Extracción del submódulo `backend/src/core/keypoints/` (`models.py`, `constants.py`, `normalization.py`, `candidates.py`, `detector.py`, `__init__.py`). Desacopló la selección de candidatos y cálculo de visibilidad manteniendo 100% retrocompatibilidad en `analisis_tiro.py`.
  - Tests Backend: Creado `backend/tests/core/test_keypoints.py` con 16 tests unitarios dedicados (total: 100 tests en verde en 0.4s).
  - Frontend: Creado `frontend/src/components/DatasetTable.tsx` con vista de dataset tabular por frame, chips cromáticos por fase, filtro de fases (regla de 3 fases: Preparación, Elevación, Liberación, descartando Seguimiento), buscador de fotograma, exportador CSV y sincronización bidireccional interactiva (`seekToFrame`) con el reproductor de video.
  - Integrado en `frontend/src/components/AnalysisDetail.tsx` con selector de vista ("Vista Completa", "Solo Gráficos", "Solo Dataset Tabular") y estilos responsivos en `frontend/src/styles.css`.
  - Frontend verificado con `npm run build:web` (`tsc --noEmit && vite build`) con exit code 0.

- **T2 — backend restructure.** Python code moved into `backend/{models,src/api,src/core,tests}`
  via `git mv`; `packages/api/` removed; requirements consolidated into
  `backend/requirements.txt`; all default paths anchored to env vars with absolute
  `Path(__file__)` fallbacks; tests self-bootstrap from `Path(__file__)`.
  Verified: 84 tests OK; CWD smoke from `/tmp` resolves absolute model/data paths.
- **F1 — frontend migration.** `git mv packages/web frontend` (20 renames); dangling
  workspace symlink removed; `frontend/vite.config.ts` proxy driven by
  `API_PROXY_TARGET` (fallback `API_PORT`/5001) with `host: true`.
  Verified: `npm run build` (`tsc --noEmit && vite build`) exit 0; proxy proven
  with a live backed listener.
- **F2 — data cleanup.** 9 videos moved to `data/raw/`, 6 CSV/PNG to `data/processed/`;
  `outputs/` merged and removed; `.gitignore` rewritten (media ignored, `.gitkeep`
  negated). Verified: no root-level `.mp4/.webm/.csv/.png`; `git add data` stages
  only the two `.gitkeep`.
- **Tooling.** gentle-ai upgraded 3.7.0 → 4.2.0 (`gentle-ai doctor`: healthy,
  8 passed / 0 failed); v4 model assignment applied.

## In progress

- **T3 — infra, docs and cleanup (phases F3–F6), inline, no subagents.**
  - F3: `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`.
  - F4: README rewrite (`cognitive-doc-design` skill), root `package.json`,
    delete empty `packages/` and root `__pycache__/`, fix stale docs/UI copy.
  - F5: 84 tests, `tsc --noEmit && vite build`, `docker compose config`.
  - F6: work-unit commits per completed phase.
- **`engram` upgrade 1.20.0 → 3.4.0** (`brew upgrade --formula engram`) — authorized, pending.

## Blocked

### RDD review of the T2 candidate — `review-readability`

- Lineage `review-bca65887db626fe5`; candidate = `--committed-only` on `c698fda`.
- Authority: `state: reviewing`, `generation: 1`; failed capture attempts do **not**
  burn authority. Candidate trees are frozen by hash, so further worktree edits do
  not invalidate the review.
- **3 of 4 lenses admitted:** `review-risk`, `review-resilience`, `review-reliability`.
- **`review-readability` not admitted** after 4 attempts:
  - 17:02 (deepseek) → truncated JSON (`scan ended at byte 3447`);
  - 17:08, 17:12 (deepseek) → empty output;
  - post-restart on `opencode/big-pickle` → empty output again.
- Rejected payload kept at
  `.git/gentle-ai/rejected-results/review-bca65887db626fe5/review-readability-1-fdf3af6ecc38.json`.
- The failure is **not** purely a model output limit: it persists after switching
  the lens to big-pickle. Likely cause is in the review transport/session or in the
  submitted prompt shape (the full materialized block is sent instead of the single
  bare binding line).
- Options to unblock: (a) diagnose the transport/session and force the bare
  binding line; (b) wait for the Google free-tier quota reset (~18:51 local) and
  retry on `google/gemini-3.8-flash`; (c) accept 3/4.

### Google free-tier quota (blocks Gemini-backed agents)

- `gemini-3.8-flash` free tier: 20 requests/day per model — exhausted; reset
  ≈ 2026-10-16T23:51Z (≈18:51 local). Blocks `jd-judge-a/b`, `gentle-ai-verify`,
  `gentle-ai-worker`, `gentleman`.

### Dev servers down

- Previously running Flask (`127.0.0.1:5001`) and Vite (`[::1]:5173`) died with the
  runtime restarts; must be relaunched for UI smoke testing.

## Environment and tooling changes

- **gentle-ai 4.2.0**; managed agents: `opencode, antigravity, windsurf`.
- **Model map** (`~/.config/opencode/opencode.jsonc`, 14 agents):
  - `review-readability` → `opencode/big-pickle` (line 105; changed from deepseek).
  - `review-risk`, `review-resilience`, `review-reliability`, `review-refuter` →
    `opencode/deepseek-v4.1-flash-free`.
  - `gentle-orchestrator` → `opencode/big-pickle`.
  - `gentle-ai-verify`, `gentle-ai-worker`, `gentleman`, `jd-judge-a`, `jd-judge-b`
    → `google/gemini-3.8-flash`; `review-validator` → `google/gemini-3.1-flash-lite`;
    `gentle-ai-explore` → `opencode/nemotron-3.5-lightning-free`.
- Config backups (most recent first):
  `opencode.jsonc.pre-readability-bigpickle-20261016-122708`,
  `…pre-deepseek-review-20261016-114552`, `…pre-bigpickle-review-20261016-113129`,
  `…pre-4.2.0-20261016-104749`.
- OpenCode does **not** hot-reload config; restarts were required. Current runtime
  PID `236433` (loaded the big-pickle mapping for `review-readability`).

## Next steps

1. Diagnose or work around the `review-readability` capture (see Blocked): force the
   single bare `GENTLE_AI_REVIEW_BINDING` line as the task prompt, or retry on Gemini
   after the quota reset, and close the review once 4/4 lenses are captured.
2. Implement phases F3 → F6 inline (Dockerfiles/compose, README + cleanup, checks,
   work-unit commits).
3. Upgrade `engram` 1.20.0 → 3.4.0.

## Relevant files

- `odd/tasks/clean-architecture-migration.md` — feature document (T1/T2 and F1/F2 done; F3–F6 pending).
- `backend/src/api/app.py` — Flask API; env-anchored path resolution; stale `outputs/` comment (~line 651).
- `backend/src/core/analisis_tiro.py` — analysis core; `MODEL_PATH`/`DATA_RAW_DIR`/`DATA_PROCESSED_DIR`.
- `backend/tests/test_analisis_tiro.py` (71), `backend/tests/test_app.py` (13).
- `backend/requirements.txt` — pinned dependencies.
- `frontend/vite.config.ts` — `API_PROXY_TARGET` proxy wiring.
- `frontend/README.md`, `frontend/src/components/EmptyState.tsx` — stale docs/UI copy (F4).
- `.gitignore` — media ignored under `data/raw` / `data/processed`.
- `data/raw/`, `data/processed/` — payloads (gitignored; `.gitkeep` only).
- `packages/` — empty directory; remove in F4.
- `~/.config/opencode/opencode.jsonc` — agent/model configuration.
- `~/.config/opencode/plugins/opencode-review-transport.ts` — review transport plugin.
