# Changelog

## 1.1.1 - Audit remediation

### Fixed

- Strip terminal escape sequences, C0/C1 controls, and bidirectional controls from human-readable CLI output.
- Reconcile the 18-asset production mix with 20 platform placements using explicit source-asset reuse and a rotating creative format allocation.
- Return independent copies of the weekly review agenda.

### Added

- Add Ruff and mypy CI gates, immutable GitHub Actions v7 pins, and full three-runner isolated wheel verification.
- Add hygiene parity checks for Windows drive-relative paths, Apache-2.0 PEP 639 metadata, schemas, package version, and changelog version.

## 1.1.0 - Executable toolkit

### Added

- Installable `cfp` command and equivalent `python -m cfp` entry point. Source
  distributions include the protocol docs, worked inputs, and tests.
- Four Draft 2020-12 input schemas and an explicit `validate` command.
- Exact relative-drift bucket checks, actionable diagnostics, and policy exits.
- Three-gate quality checking using recorded human assessments and CTA matching.
- Fifteen-minute Markdown and JSON review with KPI totals, rates, and ranked posts.
- Draft cadence planning for Nigeria, the UK, Ghana, and configured custom
  markets, with IANA time zones, windows, reserved or blocked dates, and caps.
- Fictional launch inputs, a worked example, and a Mermaid workflow diagram.
- Unit and packaged CLI integration tests, including drift boundaries and DST.

### Changed

- Clarified that the drift budget is relative to each target, not percentage points.
- Replaced the initial hygiene workflow with cross-platform push and PR CI:
  packaged install, schema/example checks, Markdown structure, and privacy checks.
- Documented the handoff to human reviewers and expanded contribution and
  disclosure instructions. Added local-only output and build artifact exclusions.
- Preserved Apache-2.0 and the existing canonical attribution to Abdulrahman
  Damilare Jimoh and [Veloce Creative](https://github.com/veloce-creative). Clarified
  public example provenance in NOTICE and added legacy spelling/brand checks.
