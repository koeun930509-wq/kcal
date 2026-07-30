---
name: verify-analyze
description: Exercise POST /api/analyze end-to-end with a sample image and confirm the server never crashes and always returns 200 with a valid schema, even when Gemini or the 식약처 API fail. Use after implementing or changing the backend analyze pipeline.
---

The PRD's core non-negotiable is that `/api/analyze` never returns a 5xx for external-API failures — only request-validation failures (missing file, bad type/size) get `400`. This skill checks that promise holds.

## Steps

1. Confirm the backend is running (`GET /api/health` returns 200). If not, start it per the backend's own README/instructions and wait for it to be ready.
2. Send a real `POST /api/analyze` with a valid small image (jpg/png) as `multipart/form-data` field `image`. Confirm:
   - Status is `200`.
   - Response matches the shape in PRD §9 (`food`, `nutrition` with `source` in `public_api|ai_estimated|default`, `exercises` array with `name`/`metValue`/`durationMinutes`, `warnings` array).
   - `exercises[].durationMinutes` values are internally consistent with the MET formula in PRD §4.3 given `nutrition.calorieKcal` (recompute and compare, allow rounding).
3. Send an invalid request (no `image` field) and confirm it returns `400` with an error body — not a crash, not a 200.
4. Send an oversized or wrong-extension file and confirm `400`.
5. If you can simulate an external-API failure (e.g., temporarily point `FOOD_SAFETY_API_BASE_URL` or `GEMINI_API_KEY` at something invalid, or ask the user to do so), re-run step 2 and confirm it still returns `200` with `nutrition.source` degrading to `ai_estimated` or `default` and a non-empty `warnings` array — not an exception or 500.
6. Confirm no leftover files remain in `UPLOAD_TMP_DIR` after each request (upload-delete policy, PRD §6.3).

Report pass/fail per step. Any 500, hang, or leftover temp file is a defect against the PRD's server-never-dies requirement — flag it clearly rather than treating it as a minor issue.
