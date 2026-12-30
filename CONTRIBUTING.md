# Contributing

Thank you for helping improve Creative Forge (CFP v1.1).

## Guidelines

1. Keep contributions **vendor-neutral and placeholder-safe**. Use `[ORG_NAME]`, `[BRAND_NG]`, `[BRAND_UK]`, `[BRAND_GH]`, `[CREATIVE_1]`, `[PRIMARY_CTA]`, and `[REGION]` instead of real client names, staff names, account handles, emails, or phone numbers.
2. Preserve the core **3-Gate Quality Floor** and **separation of production from publishing** unless proposing a clearly reasoned protocol version bump.
3. Prefer plain, clear Markdown tables and checklists over heavy binaries (`.docx`, `.pdf`, `.xlsx`).
4. Run the checks below and manually review your diff for private names and identifiers; pattern checks are not exhaustive.
5. Keep language crisp and direct. One idea per rule, no filler.

## Before opening a pull request

```bash
python -m pip install .
git add -- <changed-paths>
python tools/check_repo.py
python -m unittest discover -s tests -v
git diff --cached --check
```

Run the repository check on the staged file set and keep the worktree copies
identical to what you intend to commit. New example packs need one JSON input per
operation. Update the corresponding schema, validation tests, and changelog
when changing an input contract. Do not submit actual operating data.
