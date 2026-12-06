# Relwatch Token-Saving Rules

## Rule

Always pass `--outdated-only --output plain` when invoking `relwatch` (`check`, `notify`, `compose`) to save tokens.
Omits up-to-date rows and Unicode table borders.

## Guidelines

1. **Batch Checks:** Prefer `task check:outdated`
   (runs `relwatch check --group apps --outdated-only --output plain` + OMV VM APT check).
2. **Direct `relwatch` Calls:**
    - `relwatch check --group apps --outdated-only --output plain`
    - `relwatch notify --group apps --outdated-only --output plain`
    - `relwatch compose docker --outdated-only --output plain`
3. **Exceptions:**
    - User explicitly asks for exact installed version of up-to-date target(s) or full list ->
      drop `--outdated-only`, keep `--output plain` (e.g. `relwatch check <app> --output plain`).
    - Structured parsing needed -> use `--output json` inside `ctx_execute`.
