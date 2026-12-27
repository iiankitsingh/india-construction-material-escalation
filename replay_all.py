"""Replay all six existing numerical studies without network access or new inputs.

Run from any working directory with Python 3.12 or compatible standard library.
Original data, archived figures, paper and checksums are read-only inputs.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
EXTENSIONS = (
    "revision-risk-audit",
    "vintage-forecast-backtest",
    "basket-weight-sensitivity",
    "material-comovement-decomposition",
    "within-window-gap-paths",
)
HISTORICAL_MANIFEST = "63a5a800f5758be53db32e6062970c8220a60c64f2340aea3376311e94227d77"
ROOT_CSVS = ("indices.csv", "materials.csv", "selected_vintages.csv",
             "window_summary.csv", "windows.csv")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(cwd: Path, *args: str) -> str:
    result = subprocess.run([sys.executable, "-E", "-B", *args], cwd=cwd,
                            check=True, capture_output=True, text=True)
    return result.stdout + result.stderr


def verify_manifest(directory: Path, manifest: Path, *, skip=()) -> int:
    """Check every recorded payload (with only explicit exclusions)."""
    seen = set()
    checked = 0
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-f]{64})\s+(.+)", line)
        if match is None:
            raise ValueError(f"Malformed checksum in {manifest}: {line!r}")
        digest, name = match.groups()
        rel = Path(name)
        if rel.is_absolute() or ".." in rel.parts or rel in seen:
            raise ValueError(f"Invalid or duplicate manifest entry: {name}")
        seen.add(rel)
        if rel.as_posix() in skip:
            continue
        actual = sha256(directory / rel)
        if actual != digest:
            raise ValueError(f"Checksum mismatch: {directory / rel}")
        checked += 1
    if not seen or not set(map(Path, skip)).issubset(seen):
        raise ValueError(f"Missing expected manifest entries in {manifest}")
    return checked


def compare(archive: Path, fresh: Path, names: tuple[str, ...]) -> int:
    """Reject missing, extra or byte-different regenerated files."""
    actual = {f.name for f in fresh.iterdir()}
    archives = {f.name for f in archive.iterdir()}
    expected = set(names)
    if actual != expected or not expected.issubset(archives):
        raise ValueError(f"Unexpected replay/archived files: {actual ^ expected}, "
                         f"missing archive: {expected - archives}")
    for name in names:
        if sha256(archive / name) != sha256(fresh / name):
            raise ValueError(f"Replay differs: {archive / name}")
    return len(names)


def test_count(output: str) -> int:
    match = re.search(r"(?m)^Ran (\d+) tests? in ", output)
    if match is None or not re.search(r"(?m)^OK\s*$", output):
        raise ValueError("Unit-test count or success marker absent")
    count = int(match.group(1))
    if count <= 0:
        raise ValueError("No tests discovered")
    return count


def verify(root: Path = ROOT) -> dict:
    root = root.resolve()
    manifest = root / "SHA256SUMS"
    if sha256(manifest) != HISTORICAL_MANIFEST:
        raise ValueError("Original historical manifest changed")
    # The root README is a living index, not a frozen paper artifact.
    manifest_entries = verify_manifest(root, manifest, skip=("README.md",))
    manifest_entries += verify_manifest(root, root / "FROZEN.sha256")
    manifest_entries += verify_manifest(root, root / "PROTOCOL.sha256")
    for name in EXTENSIONS:
        sub = root / name
        if name == "material-comovement-decomposition":
            manifest_entries += verify_manifest(sub, sub / "FROZEN.sha256")
            manifest_entries += verify_manifest(sub, sub / "ARTIFACTS.sha256")
        else:
            manifest_entries += verify_manifest(sub, sub / "SHA256SUMS")
            # The path in the within-window protocol manifest is root-relative.
            base = root if name == "within-window-gap-paths" else sub
            manifest_entries += verify_manifest(base, sub / "PROTOCOL.sha256")

    runner_tests = test_count(run(root, "-m", "unittest", "-v", "test_replay_all.py"))
    counts = {}
    with tempfile.TemporaryDirectory(prefix="wpi-replay-") as temporary:
        scratch = Path(temporary)
        # Core calculations: verify the archived full table set as well as fresh.
        fresh = scratch / "original"
        tests = test_count(run(root, "-m", "unittest", "-v", "test_study.py",
                               "test_verify_frozen_tables.py"))
        run(root, "verify_frozen_tables.py", "--out", str(root / "results"))
        run(root, "study.py", "--out", str(fresh))
        run(root, "audit.py", "--out", str(fresh))
        run(root, "verify_frozen_tables.py", "--out", str(fresh))
        counts["original"] = {"tests": tests, "exact_files":
                              compare(root / "results", fresh, ROOT_CSVS)}
        for name in EXTENSIONS:
            sub = root / name
            fresh = scratch / name
            tests = test_count(run(sub, "-m", "unittest", "-v"))
            if name == "revision-risk-audit":
                source = str(root / "data/observations_all_vintages.csv")
                run(sub, "revision_audit.py", "--source", source, "--out", str(fresh))
                run(sub, "audit.py", source, str(fresh))
            elif name == "vintage-forecast-backtest":
                run(sub, "backtest.py", "--out", str(fresh))
                run(sub, "audit.py", "--out", str(fresh))
            elif name == "basket-weight-sensitivity":
                run(sub, "sensitivity.py", "--out", str(fresh))
                run(sub, "audit_vertices.py", "--out", str(fresh))
            elif name == "material-comovement-decomposition":
                run(sub, "study.py", "--source", str(root), "--out", str(fresh))
                run(sub, "audit.py", "--source", str(root), "--out", str(fresh))
                run(sub, "figure.py", str(fresh))
            else:
                run(sub, "study.py", "--source", str(root), "--out", str(fresh))
                run(sub, "audit.py", "--source", str(root), "--out", str(fresh))
            archive = sub / "results"
            filenames = tuple(sorted(p.name for p in archive.iterdir() if p.is_file()))
            counts[name] = {"tests": tests, "exact_files": compare(archive, fresh, filenames)}
    return {"manifest_entries_checked": manifest_entries,
            "historical_readme_excluded": True, "studies": counts,
            "runner_tests": runner_tests,
            "tests": runner_tests + sum(v["tests"] for v in counts.values()),
            "byte_identical_files": sum(v["exact_files"] for v in counts.values())}


if __name__ == "__main__":
    import json
    print(json.dumps(verify(), indent=2, sort_keys=True))
