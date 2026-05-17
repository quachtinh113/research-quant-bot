# Frontend Build Verification Checklist

Phase 6 (E2E Hardening) **CANNOT** start until this build check passes.

## 1. Required Node/npm check commands

First, verify that Node.js and npm are installed and available in your system path:
```bash
node -v
npm -v
```

## 2. Frontend build commands

If the previous step is successful, proceed with the frontend dependency installation and build:
```bash
cd frontend
npm install
npm run build
```

## 3. Pass criteria

The build verification is considered successful ONLY if all of the following are true:
- `npm install` exits successfully with no critical errors.
- `npm run build` exits successfully with exit code `0`.
- There are **no TypeScript compilation errors**.
- There are **no Vite build errors**.

## 4. Fail criteria

The build verification is considered FAILED if any of the following occur:
- `npm` is missing or not recognized as a command.
- A TypeScript compile error is thrown during build.
- A Vite build error is thrown during build.
- The frontend code is discovered to call mutating HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`).
- The frontend code contains execution buttons, Telegram send triggers, or risk override controls.

## 5. Phase Rule

**Phase 6 E2E Hardening is strictly BLOCKED until this frontend build check passes.**
