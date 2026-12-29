"""Compare the built CLI against the pinned upstream offline examples."""
import argparse
import os
import subprocess
import tempfile
from pathlib import Path

DEFAULT_PACK = Path(__file__).resolve().parents[1] / "dist/universal"


def replay(entry, case, lean, fixture):
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "out"
        env = {"PATH": os.environ["PATH"], "HOME": tmp}
        if lean:
            args = [case / (case.name + ".lean"), "main"]
            env["STATECHART_LEAN_REPLAY"] = str(case)
            expected = int((case / "expected.exit").read_text())
            files = ["report.md", "lemmas.mmd", "facts.json", "proof.mmd"]
        else:
            args = [case / (case.name + ".tla")]
            if (case / "view.mjs").is_file():
                args.extend(["--view", case / "view.mjs"])
            env.update(JAVA=str(fixture / "java.ts"), TLA2TOOLS="tla2tools.jar", STATECHART_REPLAY=str(case))
            verdict = case / "verdict-1.exit"
            code = int(verdict.read_text()) if verdict.exists() else 0
            expected = 0 if code == 0 else 1 if code in (11, 12, 13) else 2
            files = ["report.md", "chart.mmd"]
        result = subprocess.run([entry, *args, "--out", output], check=False,
                                capture_output=True, timeout=30, env=env, cwd=tmp)
        if result.returncode != expected or result.stderr:
            raise ValueError(f"{case.name} returned {result.returncode}: {result.stderr.decode()}")
        for name in files:
            reference, actual = case / name, output / name
            if reference.exists() != actual.exists() or (reference.exists() and reference.read_bytes() != actual.read_bytes()):
                raise ValueError(f"Output differs for {case.name}/{name}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, help="pstack source directory at the pinned commit")
    cli.add_argument("--pack", type=Path, default=DEFAULT_PACK, help="built adapter directory")
    options = cli.parse_args()
    fixture = options.source.resolve() / "skills/statechart/scripts/test"
    entry = options.pack.resolve() / "skills/pstack-statechart/scripts/statechart"
    for name in ("corpus", "lean-corpus"):
        cases = sorted(p for p in (fixture / name).iterdir() if p.is_dir())
        if not cases:
            raise ValueError(f"No fixtures in {name}")
        for case in cases:
            replay(entry, case, name == "lean-corpus", fixture)
        print(f"{name}: {len(cases)} cases matched upstream")
