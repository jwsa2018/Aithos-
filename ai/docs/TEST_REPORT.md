# Integration test report

Tested on 2026-12-03. No commit or push was performed.

## Python AI pipeline

Status: **passed**.

- `pytest`: 5 passed with no warnings.
- Python bytecode compilation: passed for `src/` and `tests/`.
- CLI reproduction without a tariff: passed; 2,920 predictions, 140 anomalies, and 6 diesel candidates were generated, and backend export was correctly withheld.
- Freshly trained prediction values match the supplied 2025 prediction CSV within `1e-10` relative and absolute tolerance for expected consumption, residual, and Z-score.
- Classification distribution matches the supplied final notebook: 2,780 normal, 92 cooling degradation, 36 electrical waste, and 12 critical failure.
- Backend adapter test: 2,920 rows, exact field set, `SRS_v3`, `validated`, supported classes only, finite numbers, and deployment-owned carbon fields.
- Missing-tariff test: passed; the exporter fails closed rather than inventing a financial result.
- Provenance check: all 17 integrated source artifacts are byte-identical to the supplied archive after renaming, verified by SHA-256.

## C# backend

Status: **restore passed; full build failed on pre-existing API namespace resolution**.

`Aithos.Domain`, `Aithos.Application`, and `Aithos.Infrastructure` compiled. `Aithos.Api` failed because `AnalysisController.cs` does not import the namespaces containing:

- `AnalysisNotFoundException` and `AnalysisInputException` (`Aithos.Application.Features`); and
- `ClaudeApiException` (`Aithos.Infrastructure.AI`).

These files were not changed by the AI integration. The build also reports existing moderate/high NuGet vulnerability warnings for transitive `System.Security.Cryptography.Pkcs` 9.0.4 (`GHSA-2fmv-rv2c-59x7` and `GHSA-846f-f764-76mx`). Dependency remediation should be handled separately and regression-tested.

## TypeScript frontend

Status: **build not reached because both checked-in lockfiles are stale**.

- `npm ci` reports `package.json` / `package-lock.json` mismatch: `@emnapi/core@1.11.3` and `@emnapi/runtime@1.11.3` are absent from the lockfile.
- `bun install --frozen-lockfile` reports `package.json` / `bun.lock` mismatch: `@hookform/resolvers` was removed after the lockfile was saved.
- A non-lockfile npm install was attempted without changing tracked files, but the sandboxed Windows filesystem rejected a scoped `node_modules` directory with `EPERM`. The generated partial directory was removed.

No frontend source or lockfile was modified. These failures are independent of the new `ai/` directory.

## Security and data checks

- No credentials or private-key patterns were found in the supplied AI archive or new integration files.
- No subscriber PII or telecom device/subscriber identifiers were found in the supplied tables.
- Serialized joblib artifacts were preserved but are not loaded by the default pipeline.
- Public-release permission and synthetic-data provenance remain unverified because the archive contains no data license or generation script.

