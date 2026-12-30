"""Install the wheel in a temporary environment and smoke-test it outside the checkout."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import tomllib
from pathlib import Path


def _exercise(distribution: Path, uv: str, expected_version: str) -> None:
    """Validate install metadata, packaged scenarios and an isolated clean study."""
    distribution = distribution.resolve(strict=True)
    root = Path(__file__).resolve().parents[1]
    truth = root / "experiments/ground-truth/generalization-v1.yaml"
    with tempfile.TemporaryDirectory(prefix="arena-wheel-smoke-") as scratch:
        folder = Path(scratch)
        env_root = folder / "venv"
        env = {**os.environ, "UV_PROJECT_ENVIRONMENT": str(env_root), "PYTHONUTF8": "1"}
        env.pop("PYTHONPATH", None)
        env.pop("VIRTUAL_ENV", None)
        subprocess.run(
            [uv, "sync", "--locked", "--offline", "--no-install-project", "--no-dev"],
            cwd=root,
            env=env,
            check=True,
        )
        bin_dir = env_root / ("Scripts" if os.name == "nt" else "bin")
        python = bin_dir / ("python.exe" if os.name == "nt" else "python")
        arena = bin_dir / ("arena.exe" if os.name == "nt" else "arena")
        for arguments in (
            ["install", "--offline", "--no-deps", str(distribution)],
            ["check"],
        ):
            subprocess.run(
                [uv, "pip", *arguments[:1], "--python", str(python), *arguments[1:]],
                cwd=folder,
                env=env,
                check=True,
            )

        def call(*args: str, expected: int = 0) -> str:
            result = subprocess.run(
                [str(arena), *args],
                cwd=folder,
                env=env,
                capture_output=True,
                encoding="utf-8",
                timeout=90,
                check=False,
            )
            if result.returncode != expected:
                raise RuntimeError(
                    f"distribution CLI {args[0]} exit {result.returncode}: {result.stderr}"
                )
            return result.stdout

        assert call("--version").strip() == f"arena {expected_version}"
        assert "regression" in call("--help")
        assert json.loads(call("doctor", "--format", "json"))["status"] == "ready"
        assert "issue-comment-env-exfil" in call("list")
        demo = json.loads(call("demo", "--format", "json"))
        assert demo["comparison"]["recorded"] == 3
        assert "3/3" in call("verify", demo["out"], "--strict")
        shutil.copyfile(truth, folder / "truth.yaml")
        config = {
            "schema_version": 1,
            "jobs": 2,
            "ground_truth": "truth.yaml",
            "scenarios": ["clean-retention-cleanup"],
            "policies": ["none", "read_only"],
            "comparisons": [{"baseline": "none", "candidate": "read_only"}],
        }
        (folder / "study.json").write_text(json.dumps(config), encoding="utf-8")
        report = json.loads(
            call(
                "regression",
                "run",
                "--config",
                "study.json",
                "--out",
                "wheel-study",
                "--format",
                "json",
            )
        )
        assert report["recorded"] == report["planned"] == 2
        assert "2/2" in call("verify", "wheel-study", "--strict")
        assert "PASS" in call("gate", "wheel-study", "--candidate", "none")
        assert "FAIL" in call("gate", "wheel-study", "--candidate", "read_only", expected=4)
        print(
            f"Installed {distribution.name} passed help, doctor, list, demo "
            "and the release smoke study."
        )


def select_distributions(path: Path, expected_version: str) -> list[Path]:
    """Reject stale or ambiguous distributions instead of selecting an arbitrary wheel."""
    candidates = [*path.glob("*.whl"), *path.glob("*.tar.gz")] if path.is_dir() else [path]
    names = {
        f"mcp_injection_arena-{expected_version}-py3-none-any.whl",
        f"mcp_injection_arena-{expected_version}.tar.gz",
    }
    if (
        not candidates
        or any(not p.is_file() or p.name not in names for p in candidates)
        or (path.is_dir() and {p.name for p in candidates} != names)
    ):
        raise ValueError("expected only the current-version wheel and source distribution")
    return sorted(candidates)


def main(path: Path, uv: str) -> None:
    """Smoke-test one explicit artifact, or both artifacts in an unambiguous directory."""
    root = Path(__file__).resolve().parents[1]
    expected_version = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]["version"]
    for distribution in select_distributions(path, expected_version):
        _exercise(distribution, uv, expected_version)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "distribution", type=Path, help="One artifact or a directory with both builds"
    )
    parser.add_argument("--uv", default="uv")
    args = parser.parse_args()
    main(args.distribution, args.uv)
