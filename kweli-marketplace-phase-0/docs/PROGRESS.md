# Development progress log

Newest first.

## Phase 0: project foundation

**Status:** built and tested on Linux. Waiting for Eddie to run it on Windows.

**Built**
- One command starts the website, API, PostgreSQL, file storage and email viewer.
- API with a health endpoint, and settings that name any missing value.
- Website that shows whether the API is alive, and forwards `/api/v1` to it.
- Automatic checks on GitHub: style, types, tests, known vulnerabilities, and a full container start.

**Decisions made while building**

| Decision | Reason |
|---|---|
| TypeScript 6.0.3, not 7 | Next.js's lint rules do not support 7 yet |
| Requests are forwarded in `frontend/src/proxy.ts`, not `next.config.ts` | The API address is read when the site runs, so staging and production can use the same image |
| Database port 5433 on your computer | Avoids a clash with a PostgreSQL already installed |
| File changes are checked every second | Windows drives do not announce changes to containers |
| No empty folders for later phases | Each phase creates what it needs |

**Known points**
- Installing web packages prints "ERESOLVE overriding peer dependency". Some lint plugins have not declared support for ESLint 10. Linting was tested and works.
- The health endpoint does not check the database yet. That comes in Phase 2.
