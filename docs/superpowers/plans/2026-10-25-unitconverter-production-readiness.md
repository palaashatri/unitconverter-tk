# Unit Converter Production Readiness Plan

This implementation is split into three independently reviewable plans because the design covers conversion math, desktop UX/persistence, and release engineering.

1. [Conversion reliability](2026-10-25-conversion-reliability.md) audits existing factors, corrects known issues, adds the four new conversion domains, and verifies every unit and pair.
2. [Desktop experience](2026-10-25-desktop-experience.md) adds local settings/history, the expression field, and the four new UI tabs. It depends on the pure converters from plan 1.
3. [Release and documentation](2026-10-25-release-and-documentation.md) modernizes CI, adds signed release paths and package checks, and updates user/maintainer instructions. It depends on plans 1 and 2.

The signing portion can be implemented and checked without credentials, but successful signed publication requires maintainers to configure the Windows publisher certificate and Apple Developer ID/notarization secrets in repository settings.

## Verified status (2026-12-07)

- All tasks in the three split plans are checked, and `pytest -q` (228 tests) plus the fatal Flake8 command pass locally on Python 3.13.9; CI is green on `main`.
- **Blocked: signed release publication.** The repository has none of the required signing secrets (`WINDOWS_SIGNING_CERTIFICATE`, `WINDOWS_SIGNING_PASSWORD`, `APPLE_CERTIFICATE`, `APPLE_CERTIFICATE_PASSWORD`, `APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD`, `APPLE_TEAM_ID`) configured; `gh secret list` shows only `GH_PAT`. Exact reason: only maintainers can add the Windows publisher certificate and Apple Developer ID/notarization credentials to repository Actions secrets. Until then, tagged releases stop before platform builds/publication, while CI and local unsigned builds remain usable.
- **Blocked: automatic tagging.** The `Auto Tag and Release` workflow is `disabled_manually` in repository settings (disabled 2026-10-25), so pushes to `main` do not create the patch tag described in AGENTS.md. Re-enabling it would resume automatic tag/release attempts, so it is left to a maintainer decision rather than changed here. Manual `vMAJOR.MINOR.PATCH` tags still use the Tagged Release path.
