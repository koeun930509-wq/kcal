# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

Implemented: `frontend/`(React+Vite)와 `backend/`(Flask)가 실제 `POST /api/analyze`로 연결되어 있다. Full spec (data model, API contracts, screens): @PRD.md

## Structure

```
frontend/   React + Vite
backend/    Python 3.12 + Flask
```

## Hard constraints (from PRD, do not deviate)

- Gemini SDK: `google-genai` only. Never use the legacy `google-generativeai` package (deprecated/unsupported).
- Backend endpoints are fixed at exactly two: `GET /api/health`, `POST /api/analyze`. Do not add others without updating PRD.md first.
- CORS must allow-list the frontend origin only (`FRONTEND_ORIGIN` env var) — never wildcard `*`.
- `POST /api/analyze` must always return `200` with a valid response schema, even when Gemini and the 식약처 API both fail. Only request-validation errors (missing file, bad type/size) return `400`. Every external call (Gemini, 식약처) needs its own try/except so failures degrade gracefully through the fallback chain (공공데이터 → Gemini 추정 → 기본값) instead of crashing the request.
- Uploaded images are temp-stored per request and always deleted in a `finally` block before the response returns — regardless of success/failure. No persistent image storage. Storage path comes from `UPLOAD_TMP_DIR` and must branch by env var only, never a hardcoded environment check: local default `backend/uploads`, Vercel deploy `/tmp` (Vercel serverless functions can only write to `/tmp`).
- Exercise duration is calculated server-side with a fixed MET formula (PRD §4.3), not via Gemini.
- API 응답 JSON의 필드명은 PRD.md §9(데이터 모델)에 정의된 것과 100% 동일하게 유지한다 — 프론트/백엔드 어느 쪽에서도 임의로 필드명을 바꾸거나 축약하지 않는다 (예: `calorieKcal`을 `calories`로, `estimatedWeightG`를 `weight`로 바꾸지 않음).

## Secrets and env vars

- `GEMINI_API_KEY`(Gemini API 인증 키), `FOOD_SAFETY_API_KEY`(식약처 식품영양성분DB API 인증키) 등 모든 시크릿은 `.env` 파일에만 두고 코드에 직접 적지 않는다. 전체 목록은 PRD §7.1 참고.
- 백엔드 앱 시작 시 `python-dotenv`의 `load_dotenv()`로 `.env` 값을 불러온다. 필수 키(`GEMINI_API_KEY`, `FOOD_SAFETY_API_KEY`, `FRONTEND_ORIGIN`)는 `os.environ["KEY"]`로 접근해 누락 시 즉시 기동 실패(fail-fast)하게 한다.
- 이 키들은 **backend에만** 존재한다. frontend 코드(`.env`, 소스, 번들)에 절대 넣지 않는다 — Vite는 `VITE_` 접두사 변수를 클라이언트 번들에 그대로 노출하므로, 실수로 `VITE_GEMINI_API_KEY` 같은 이름을 만들면 브라우저에서 키가 그대로 유출된다.
- `.env`는 반드시 `.gitignore`에 포함한다.

## Gemini Vision prompt rule

- 음식 인식 프롬프트에서 `food_name`(음식명)은 반드시 한글로만 추출하도록 명시한다. 영문/로마자로 나오면 식약처 식품영양성분DB 검색이 매칭되지 않기 때문이다. 프롬프트에 "음식명은 반드시 한국어로 응답" 같은 명시적 제약과 예시를 포함시킨다.

## Build order (do not skip or reorder)

1. **프론트엔드를 하드코딩된 가짜 데이터로 먼저 완성한다** — PRD §9 스키마 형태의 목업 JSON으로 3개 카드(음식 정보/영양정보/운동 소비) UI를 끝까지 만든다.
2. **그다음 백엔드를 연결한다** — 목업 데이터를 실제 `POST /api/analyze` 호출로 교체한다. 이 시점에는 정상 경로(happy path)만 동작하면 된다.
3. **예외 처리는 마지막에 추가한다** — Gemini 실패, 식약처 조회 실패, 파일 검증 실패 등 fallback/에러 케이스는 정상 경로가 끝난 뒤에 붙인다.
   이 순서를 지키는 이유: 실습 목적상 화면과 데이터 흐름을 먼저 눈으로 확인해야 백엔드 연동과 예외 처리가 무엇을 상대로 방어하는지 명확해진다. 순서를 바꾸면 예외 처리 코드를 검증할 화면이 없어 눈으로 확인하기 어렵다.

## Common mistakes to avoid in this kind of stack

- **CORS 프리플라이트 누락**: `multipart/form-data` 업로드는 브라우저가 OPTIONS 프리플라이트를 보낼 수 있다. `flask-cors` 설정이 `/api/*` 전체에 적용되는지 확인한다 (특정 라우트에만 데코레이터로 걸면 프리플라이트가 막힌다).
- **Gemini 응답 JSON 파싱 실패를 안 잡음**: Gemini가 마크다운 코드블록(````json ... ````)이나 설명 텍스트를 섞어 반환할 수 있다. `json.loads()` 실패를 그냥 두면 500으로 서버가 죽는다 — 반드시 try/except로 감싸고 실패 시 fallback 체인으로 넘긴다.
- **업로드 디렉토리 미생성 크래시**: `backend/uploads`가 로컬에 존재하지 않으면 파일 저장이 예외를 던진다. 앱 시작 시 `UPLOAD_TMP_DIR`가 없으면 생성하는 로직을 넣는다.
- **파일 삭제 순서 실수**: 응답을 먼저 반환하고 그 뒤에 파일을 지우면, 예외로 응답이 일찍 끝났을 때 삭제 코드가 아예 실행되지 않는다. 반드시 `try/finally`의 `finally`에서 응답 생성 전에 삭제한다.
- **원본 파일명 신뢰**: 업로드된 파일명을 그대로 저장 경로에 쓰면 경로 조작(path traversal)이나 파일명 충돌 위험이 있다. UUID 등으로 재생성한 파일명만 사용한다 (PRD §6.3).
- **한글 인코딩 깨짐**: Flask 응답에서 한글이 유니코드 이스케이프(`\uXXXX`)로 나가지 않도록 `app.config["JSON_AS_ASCII"] = False` (Flask 2.x 이하) 또는 `app.json.ensure_ascii = False` (Flask 2.3+)를 설정한다.
- **개발 중 CORS를 `*`로 풀고 방치**: 로컬 디버깅 편의로 임시로 와일드카드를 썼다가 그대로 커밋하지 않는다 — 항상 `FRONTEND_ORIGIN` 기반 allow-list로 되돌린다.
- **Windows에서 Gemini 호출 시 SSL 인증서 오류**: `google-genai`(내부적으로 `httpx` 사용)가 `[SSL: CERTIFICATE_VERIFY_FAILED] unable to get local issuer certificate`로 실패할 수 있다. API 키/모델명 문제가 아니라 `httpx`가 certifi 번들만 신뢰하고 Windows 시스템 인증서 저장소를 보지 못해서 발생한다. `pip-system-certs`는 비결정적으로만 동작해 신뢰할 수 없었고, `truststore.inject_into_ssl()`(Python `ssl` 모듈 자체를 OS 네이티브 인증서 검증으로 교체)이 안정적으로 해결한다. `requirements.txt`에 `truststore`가 포함되어 있고 `app/__init__.py` 최상단에서 `inject_into_ssl()`을 호출해야 패치가 적용된다.
- **식약처 API의 "첫 번째 결과 = 정답"은 틀린 가정**: `FOOD_NM_KR`로 검색해도 정확 일치가 없으면 API는 관련 하위분류 항목들(예: "불고기" 검색 → "덮밥_불고기", "소불고기" 등)을 순서 보장 없이 반환한다. 첫 번째 결과를 무조건 채택하면 엉뚱한 값(예: "김치찌개" 검색인데 "김치찌개_꽁치" 값)이 나온다. 정규화(공백 제거) 완전 일치를 우선 시도하고, 없으면 `difflib` 등으로 유사도 임계값 이상인 항목만 채택하며, 임계값 미만이면 매칭 실패(None)로 처리해 Gemini 추정으로 폴백시켜야 한다. 또한 이 API는 검색어에 공백이 섞이면 `totalCount=0`을 반환하는 경우가 있으므로, API 호출 자체도 정규화(공백 제거)한 문자열로 보내야 한다 — 매칭 비교 단계에서만 정규화하는 것으로는 부족하다.
