"""Build and exercise a non-editable wheel outside the repository checkout."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import venv

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_PACK = ROOT / "examples" / "fictional-launch"
SCHEMAS = ("buckets", "cadence", "quality", "review")


def run(command: list[str], cwd: Path) -> None:
    subprocess.run(command, cwd=cwd, check=True)


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="cfp-wheel-") as temporary:
        work = Path(temporary)
        wheelhouse = work / "wheelhouse"
        wheelhouse.mkdir()
        run(
            [
                sys.executable,
                "-m",
                "pip",
                "wheel",
                "--no-deps",
                "--wheel-dir",
                str(wheelhouse),
                str(ROOT),
            ],
            cwd=work,
        )
        wheels = list(wheelhouse.glob("*.whl"))
        if len(wheels) != 1:
            raise RuntimeError(f"expected one wheel, found {len(wheels)}")

        environment = work / "venv"
        venv.EnvBuilder(with_pip=True).create(environment)
        scripts = environment / ("Scripts" if os.name == "nt" else "bin")
        python = scripts / ("python.exe" if os.name == "nt" else "python")
        cli = scripts / ("cfp.exe" if os.name == "nt" else "cfp")
        run([str(python), "-m", "pip", "install", str(wheels[0])], cwd=work)
        run([str(python), "-m", "pip", "check"], cwd=work)

        schema_check = (
            "import json; from importlib.resources import files; "
            f"names = {SCHEMAS!r}; root = files('cfp.schemas'); "
            "[(lambda p: json.loads(p.read_text(encoding='utf-8')))(root.joinpath(name + '.schema.json')) "
            "for name in names]; "
            "print('All four schemas loaded from the installed wheel.')"
        )
        run([str(python), "-c", schema_check], cwd=work)
        run([str(cli), "--version"], cwd=work)
        run([str(cli), "--help"], cwd=work)

        copied_pack = work / "examples" / "fictional-launch"
        copied_pack.parent.mkdir()
        shutil.copytree(EXAMPLE_PACK, copied_pack)
        cadence_input = copied_pack / "cadence.json"
        buckets_input = copied_pack / "buckets.json"
        run([str(cli), "validate", "cadence", str(cadence_input)], cwd=work)
        run([str(cli), "buckets", str(buckets_input), "--json"], cwd=work)

    print("Isolated non-editable wheel build, dependency check, schema load, and CLI smoke tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
