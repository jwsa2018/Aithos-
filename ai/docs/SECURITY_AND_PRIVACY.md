# Security and privacy review

## Findings

- No API keys, access tokens, passwords, private keys, or connection secrets were found in the supplied AI archive.
- The repository's checked-in application settings are examples; the Claude API key is empty and the database string uses local development authentication.
- The AI tables contain generic site identifiers, dates, telemetry, model outputs, and labeled events. No names, phone numbers, subscriber identifiers, IMEI/IMSI/MSISDN values, or precise tower coordinates appear in the supplied AI files.
- The repository describes the data as synthetic, but the archive contains no generator, license, or authoritative provenance statement. Confirm public-release permission before publishing the dataset.
- Git history exposes contributor email addresses as normal commit metadata. This integration does not add new credentials, but contributors should decide whether those addresses are suitable for a public portfolio.

## Serialized model warning

Python pickle/joblib deserialization can execute arbitrary code. The preserved models are included for provenance, not loaded by the default reproducibility path. Load them only when the source archive is trusted. The package trains fresh models from CSV.

## Release guidance

- Keep real deployment `.env` and `appsettings.json` files out of Git.
- Re-run a secret scanner before publishing or accepting future artifacts.
- Confirm that the telemetry and ground-truth data are synthetic or cleared for release.
- Use an approved tariff and backend carbon configuration; do not embed confidential commercial rates in source code.

