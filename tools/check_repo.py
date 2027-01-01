"""Fail closed on unsafe tracked files, broken docs, and invalid example packs."""

import os
import re
import stat
import subprocess
import sys
import tomllib
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

from cfp.inputs import KINDS

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {"README.md", "LICENSE", "NOTICE", "SECURITY.md", "CONTRIBUTING.md",
            "CHANGELOG.md", "CODE_OF_CONDUCT.md", "AGENTS.md", "pyproject.toml",
            "protocol/CFP_V1_1_MASTER_SYSTEM.md", ".github/workflows/ci.yml",
            *(f"schemas/{kind}.schema.json" for kind in KINDS)}
AUTHOR = "Abdulrahman Damilare Jimoh"
BRAND_URL = "https://github.com/veloce-creative"
BRAND = f"[Veloce Creative]({BRAND_URL})"
DISTRIBUTION_SUMMARY = "Daily source set: 18 unique assets (10 Reels, 5 Carousels, 3 Statics) expands to 20 placements (10 Reels, 6 Carousels, 4 Statics): Instagram 6, Facebook 6, TikTok 5, X 3. C01 is reused as an X carousel thread, and S01 is adapted as an X 9:16 static. No other source asset is reused."
DISTRIBUTION_FILES = (
    "playbooks/PLATFORM_FORMAT_DISTRIBUTION.md",
    "protocol/CFP_V1_1_MASTER_SYSTEM.md",
    "agent-spec/SOCIAL_STRATEGIST_AGENT_SPEC.md",
    "sops/DAILY_WORKFLOW.md",
)
DISTRIBUTION_PLACEMENTS = {
    "Instagram": {"Reels": ("R01", "R02", "R03"), "Carousels": ("C01", "C02"), "Statics": ("S01",)},
    "Facebook": {"Reels": ("R04", "R05", "R06"), "Carousels": ("C03", "C04"), "Statics": ("S02",)},
    "TikTok": {"Reels": ("R07", "R08", "R09", "R10"), "Carousels": ("C05",), "Statics": ()},
    "X": {"Reels": (), "Carousels": ("C01",), "Statics": ("S01", "S03")},
}
CREATIVE_FORMAT_ASSIGNMENTS = {
    "Creative 1": {"Reels": 4, "Carousels": 1, "Statics": 1},
    "Creative 2": {"Reels": 3, "Carousels": 2, "Statics": 1},
    "Creative 3": {"Reels": 3, "Carousels": 2, "Statics": 1},
}
BANNED = ("Damilary" + " Cre8tive Concept", "Abdul" + "rahmon")
EMAIL = re.compile(r"[\w.!#$%&'*+/=?^`{|}~-]+@[\w-]+(?:\.[\w-]+)+", re.UNICODE)
PHONE = re.compile(r"(?<![\w.%])(?:\+?\d|\(\+?\d)[\d ().\-\t]{5,32}\d(?![\w.%])")
ISO_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
SECRET = re.compile(
    r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----|"
    r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|\bgh[pousr]_[a-zA-Z0-9]{20,}\b|"
    r"\bgithub_pat_[A-Za-z0-9_]{20,}\b|\b(?:sk-[a-zA-Z0-9_-]{20,}|xox[baprs]-[0-9A-Za-z-]{10,})\b|"
    r"\bAIza[0-9A-Za-z_-]{35}\b|\beyJ[\w-]+\.eyJ[\w-]+\.[\w-]{16,}\b|"
    r"(?i:\b(?:api[_-]?key|access[_-]?token|secret|password)\s*[:=]\s*[\x22\x27]?[A-Za-z0-9_./+@=-]{12,})"
)
HOME = re.compile(r"(?:[A-Za-z]:[\\/]+Users[\\/]|/(?:Users|home)/)[A-Za-z0-9._-]+", re.I)
WINDOWS_DRIVE_RELATIVE = re.compile(r"(?i)(?<![A-Z0-9_])[A-Z]" + re.escape(":") + r"(?![\\/])[^\\/\s,;)]{1,}")
RESTRICTED_PATH = re.compile(r"(?:^|/)(?:\.env(?:\.[^/]+)?|auth\.json|credentials[^/]*\.json)(?:$|/)|"
                             r"\.(?:pem|key|pfx|p12)$", re.I)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
H1 = re.compile(r"^ {0,3}#\s+\S")
LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(([^\s)]+)\)")


def findings(text):
    value = unicodedata.normalize("NFKC", text)
    canonical = " ".join(value.casefold().split())
    if any(banned.casefold() in canonical for banned in BANNED):
        yield "legacy branding"
    if EMAIL.search(value):
        yield "email address"
    numbers = ISO_DATE.sub("X", value)
    for candidate in PHONE.finditer(numbers):
        token = candidate[0]
        digits = sum(ch.isdecimal() for ch in token)
        # Match plain national/international forms and grouped local forms;
        # a string of isolated single digits is more likely to be a table/list.
        if 7 <= digits <= 15 and (token.isdecimal() or re.search(r"\d{2}", token)):
            yield "phone-like number"
            break
    if HOME.search(value):
        yield "local home path"
    if WINDOWS_DRIVE_RELATIVE.search(value):
        yield "local Windows drive-relative path"
    if SECRET.search(value):
        yield "potential credential material"


def tracked_files():
    raw = subprocess.check_output(["git", "ls-files", "-z", "--cached"], cwd=ROOT)
    return sorted(set(os.fsdecode(path) for path in raw.split(b"\0") if path))


def distribution_summary():
    formats = ("Reels", "Carousels", "Statics")
    all_occurrences = {}
    placement_counts = {name: 0 for name in formats}
    unique_assets = {name: set() for name in formats}
    platform_counts = {}
    for platform, groups in DISTRIBUTION_PLACEMENTS.items():
        platform_counts[platform] = sum(len(groups[name]) for name in formats)
        for name in formats:
            placement_counts[name] += len(groups[name])
            unique_assets[name].update(groups[name])
            for asset_id in groups[name]:
                all_occurrences.setdefault(asset_id, []).append((platform, name))
    creative_totals = {
        creative: sum(groups.values())
        for creative, groups in CREATIVE_FORMAT_ASSIGNMENTS.items()
    }
    creative_formats = {
        name: sum(groups[name] for groups in CREATIVE_FORMAT_ASSIGNMENTS.values())
        for name in formats
    }
    return {
        "source_by_format": {name: len(unique_assets[name]) for name in formats},
        "source_assets": sum(len(values) for values in unique_assets.values()),
        "placements_by_format": placement_counts,
        "placements": sum(placement_counts.values()),
        "placements_by_platform": platform_counts,
        "reused_assets": sorted(asset for asset, rows in all_occurrences.items() if len(rows) > 1),
        "creative_totals": creative_totals,
        "creative_by_format": creative_formats,
    }


def distribution_errors():
    summary = distribution_summary()
    errors = []
    if summary["source_by_format"] != {"Reels": 10, "Carousels": 5, "Statics": 3}:
        errors.append("source asset map must contain 10 Reels, 5 Carousels, and 3 Statics")
    if summary["source_assets"] != 18:
        errors.append("source asset map must contain 18 unique assets")
    if summary["placements_by_format"] != {"Reels": 10, "Carousels": 6, "Statics": 4}:
        errors.append("platform map must contain 10 Reel, 6 Carousel, and 4 Static placements")
    if summary["placements_by_platform"] != {"Instagram": 6, "Facebook": 6, "TikTok": 5, "X": 3}:
        errors.append("platform map must total 6 Instagram, 6 Facebook, 5 TikTok, and 3 X placements")
    if summary["placements"] != 20:
        errors.append("platform map must contain 20 placements")
    if summary["reused_assets"] != ["C01", "S01"]:
        errors.append("only C01 and S01 may be reused across platforms")
    if summary["creative_totals"] != {"Creative 1": 6, "Creative 2": 6, "Creative 3": 6}:
        errors.append("each creative must own six unique source assets")
    if summary["creative_by_format"] != {"Reels": 10, "Carousels": 5, "Statics": 3}:
        errors.append("creative format allocation must reconcile to the 10/5/3 source mix")
    for name in DISTRIBUTION_FILES:
        try:
            content = (ROOT / name).read_text(encoding="utf-8")
        except OSError:
            errors.append(f"{name}: missing distribution specification")
        else:
            if DISTRIBUTION_SUMMARY not in content:
                errors.append(f"{name}: missing identical 18-asset/20-placement contract")
    return errors


def package_parity_errors(paths):
    errors = []
    try:
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        init_text = (ROOT / "src/cfp/__init__.py").read_text(encoding="utf-8")
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    except (OSError, UnicodeError, tomllib.TOMLDecodeError):
        return ["package parity: metadata or version source could not be read"]
    if project.get("project", {}).get("license") != "Apache-2.0":
        errors.append('pyproject.toml: PEP 639 license must be "Apache-2.0"')
    schemas = {f"schemas/{kind}.schema.json" for kind in KINDS}
    missing = sorted(schemas - paths)
    if missing:
        errors.append("missing schema files: " + ", ".join(missing))
    expected = project.get("project", {}).get("version")
    init_match = re.search(r'''(?m)^__version__\s*=\s*["']([^"']+)["']\s*
    errors = []
    if not text.endswith("\n"):
        errors.append("missing final newline")
    fence = None
    headings = 0
    mermaid = False
    for n, line in enumerate(text.splitlines(), 1):
        marker = FENCE.match(line)
        if marker:
            chars, info = marker.groups()
            if fence is None:
                fence = chars
                mermaid |= info.strip() == "mermaid"
            elif chars.startswith(fence) and not info.strip():
                fence = None
            continue
        if fence is not None:
            continue
        headings += bool(H1.match(line))
        for target in LINK.findall(line):
            parts = urlsplit(target)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            path = (ROOT / name).parent / unquote(parts.path)
            try:
                relative = path.resolve().relative_to(ROOT).as_posix()
            except (ValueError, OSError):
                errors.append(f"line {n}: link escapes the repository")
                continue
            if relative not in paths and not any(p.startswith(relative + "/") for p in paths):
                errors.append(f"line {n}: broken relative link")
    if fence is not None:
        errors.append("unclosed fenced code block")
    if headings != 1:
        errors.append(f"expected exactly one H1, found {headings}")
    if name == "README.md" and not mermaid:
        errors.append("missing Mermaid architecture diagram")
    return errors


def audit():
    paths = set(tracked_files())
    errors = [f"missing tracked file {name}" for name in sorted(REQUIRED - paths)]
    errors.extend(package_parity_errors(paths))
    errors.extend(distribution_errors())
    errors.extend(mode_errors())
    for index, name in enumerate(sorted(paths), 1):
        tainted = list(findings(name))
        if tainted or RESTRICTED_PATH.search(name):
            errors.append(f"tracked entry {index}: disallowed pathname")
            continue
        path = ROOT / name
        try:
            if not stat.S_ISREG(path.lstat().st_mode) or not path.resolve().is_relative_to(ROOT):
                errors.append(f"{name}: expected a regular file inside the repository")
                continue
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            errors.append(f"{name}: missing or not valid UTF-8 text")
            continue
        if "\x00" in text:
            errors.append(f"{name}: binary content is not permitted")
            continue
        for line, text_line in enumerate(text.splitlines(), 1):
            errors.extend(f"{name}:{line}: {issue}" for issue in findings(text_line))
        if "legacy branding" in findings(text) and not any(
                line.startswith(f"{name}:") and line.endswith(": legacy branding") for line in errors):
            errors.append(f"{name}: multiline legacy branding")
        if name == "README.md" and (AUTHOR not in text or BRAND not in text):
            errors.append("README.md: required attribution missing")
        if name == "NOTICE" and (AUTHOR not in text or BRAND_URL not in text):
            errors.append("NOTICE: required attribution missing")
        if path.suffix.lower() == ".md":
            errors.extend(f"{name}: {issue}" for issue in markdown_errors(name, text, paths))
    return paths, errors


def examples(paths):
    packs = {}
    for name in sorted(p for p in paths if p.startswith("examples/") and not p.endswith(".md")):
        path = Path(name)
        if path.suffix != ".json" or path.stem not in KINDS:
            raise ValueError(f"{name}: unrecognized example config")
        packs.setdefault(path.parent, {})[path.stem] = name
    if not packs:
        raise ValueError("no tracked example configs")
    for pack, configs in packs.items():
        if set(configs) != set(KINDS):
            raise ValueError(f"{pack}: every pack must contain all four configs")
        for kind, name in configs.items():
            for args in (("validate", kind, name), (kind, name, "--json")):
                # Do not leak example content to CI logs on failure.
                call = subprocess.run([sys.executable, "-m", "cfp", *args], cwd=ROOT,
                                      capture_output=True, check=False)
                if call.returncode:
                    raise ValueError(f"{name}: {' '.join(args[:1])} failed with exit {call.returncode}")
    return sum(map(len, packs.values()))


def main():
    paths, errors = audit()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    try:
        count = examples(paths)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"Repository checks passed: {len(paths)} tracked files; {count} validated example configs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'', init_text)
    changelog_match = re.search(r"(?m)^##\s+(\d+\.\d+\.\d+)\s+-", changelog)
    if not init_match or init_match.group(1) != expected:
        errors.append("src/cfp/__init__.py: __version__ must match pyproject.toml")
    if not changelog_match or changelog_match.group(1) != expected:
        errors.append("CHANGELOG.md: first version heading must match pyproject.toml")
    return errors


def mode_errors():
    result = subprocess.check_output(
        ["git", "ls-files", "--stage", "--", "tools/check_repo.py"],
        cwd=ROOT, text=True, encoding="utf-8",
    )
    if not result or result.split()[0] != "100755":
        return ["tools/check_repo.py: tracked Git mode must be 100755"]
    return []


def markdown_errors(name, text, paths):
    errors = []
    if not text.endswith("\n"):
        errors.append("missing final newline")
    fence = None
    headings = 0
    mermaid = False
    for n, line in enumerate(text.splitlines(), 1):
        marker = FENCE.match(line)
        if marker:
            chars, info = marker.groups()
            if fence is None:
                fence = chars
                mermaid |= info.strip() == "mermaid"
            elif chars.startswith(fence) and not info.strip():
                fence = None
            continue
        if fence is not None:
            continue
        headings += bool(H1.match(line))
        for target in LINK.findall(line):
            parts = urlsplit(target)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            path = (ROOT / name).parent / unquote(parts.path)
            try:
                relative = path.resolve().relative_to(ROOT).as_posix()
            except (ValueError, OSError):
                errors.append(f"line {n}: link escapes the repository")
                continue
            if relative not in paths and not any(p.startswith(relative + "/") for p in paths):
                errors.append(f"line {n}: broken relative link")
    if fence is not None:
        errors.append("unclosed fenced code block")
    if headings != 1:
        errors.append(f"expected exactly one H1, found {headings}")
    if name == "README.md" and not mermaid:
        errors.append("missing Mermaid architecture diagram")
    return errors


def audit():
    paths = set(tracked_files())
    errors = [f"missing tracked file {name}" for name in sorted(REQUIRED - paths)]
    for index, name in enumerate(sorted(paths), 1):
        tainted = list(findings(name))
        if tainted or RESTRICTED_PATH.search(name):
            errors.append(f"tracked entry {index}: disallowed pathname")
            continue
        path = ROOT / name
        try:
            if not stat.S_ISREG(path.lstat().st_mode) or not path.resolve().is_relative_to(ROOT):
                errors.append(f"{name}: expected a regular file inside the repository")
                continue
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            errors.append(f"{name}: missing or not valid UTF-8 text")
            continue
        if "\x00" in text:
            errors.append(f"{name}: binary content is not permitted")
            continue
        for line, text_line in enumerate(text.splitlines(), 1):
            errors.extend(f"{name}:{line}: {issue}" for issue in findings(text_line))
        if "legacy branding" in findings(text) and not any(
                line.startswith(f"{name}:") and line.endswith(": legacy branding") for line in errors):
            errors.append(f"{name}: multiline legacy branding")
        if name == "README.md" and (AUTHOR not in text or BRAND not in text):
            errors.append("README.md: required attribution missing")
        if name == "NOTICE" and (AUTHOR not in text or BRAND_URL not in text):
            errors.append("NOTICE: required attribution missing")
        if path.suffix.lower() == ".md":
            errors.extend(f"{name}: {issue}" for issue in markdown_errors(name, text, paths))
    return paths, errors


def examples(paths):
    packs = {}
    for name in sorted(p for p in paths if p.startswith("examples/") and not p.endswith(".md")):
        path = Path(name)
        if path.suffix != ".json" or path.stem not in KINDS:
            raise ValueError(f"{name}: unrecognized example config")
        packs.setdefault(path.parent, {})[path.stem] = name
    if not packs:
        raise ValueError("no tracked example configs")
    for pack, configs in packs.items():
        if set(configs) != set(KINDS):
            raise ValueError(f"{pack}: every pack must contain all four configs")
        for kind, name in configs.items():
            for args in (("validate", kind, name), (kind, name, "--json")):
                # Do not leak example content to CI logs on failure.
                call = subprocess.run([sys.executable, "-m", "cfp", *args], cwd=ROOT,
                                      capture_output=True, check=False)
                if call.returncode:
                    raise ValueError(f"{name}: {' '.join(args[:1])} failed with exit {call.returncode}")
    return sum(map(len, packs.values()))


def main():
    paths, errors = audit()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    try:
        count = examples(paths)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"Repository checks passed: {len(paths)} tracked files; {count} validated example configs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
