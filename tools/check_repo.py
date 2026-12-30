"""Fail closed on unsafe tracked files, broken docs, and invalid example packs."""

import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import unicodedata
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
    if SECRET.search(value):
        yield "potential credential material"


def tracked_files():
    raw = subprocess.check_output(["git", "ls-files", "-z", "--cached"], cwd=ROOT)
    return sorted(set(os.fsdecode(path) for path in raw.split(b"\0") if path))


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
