# Release validation

The [CI workflow](../.github/workflows/ci.yml) runs the full offline test suite,
Ruff lint and formatting, strict mypy, CLI help, evidence verification and
passing/failing gate checks on Ubuntu and Windows with Python 3.11, 3.12 and 3.13.
Each job builds the current wheel and source distribution and installs both into
separate environments outside the checkout. The exact commit and job results
are available in [GitHub Actions](https://github.com/trungvt1108/MCP-PolicyCheck/actions).

Tests cover paired matching, missing and duplicate observations, incompatible
protocols, checksums, recomputed reports, malformed configuration, fixture
isolation, timeouts and existing output directories. The verified-evidence gate
test includes an incomplete observation outside the selected clean pair. Partial
evidence is an explicit configuration choice, with separate pair coverage rules.

Windows may skip two filesystem tests when the account lacks symlink privileges.
Those tests execute on Linux. Tests use scripted agents and local fixtures;
the suite blocks non-loopback socket connections in the test process.

## Reproduce source checks

```sh
uv sync --locked
uv run --locked --offline ruff check .
uv run --locked --offline ruff format --check .
uv run --locked --offline mypy --strict arena
uv run --locked --offline pytest -ra
git diff --check
```

## Reproduce distribution checks

Choose a fresh build directory. Dependency and build-backend downloads may be
needed before the offline installation smoke can run.

```sh
uv build --out-dir dist/release
uv run --locked --offline python scripts/release_smoke.py dist/release
```

The smoke rejects stale or multiple versions in the directory. It exercises
version, help, doctor, packaged fixtures, a clean demo, fresh evidence, verification
and passing/failing gates. It accepts a single explicit current-version wheel or
source distribution as well.

Evidence verification and experiment re-execution are separate checks. See
[reproducibility](reproducibility.md), [core results](experimental-results.md) and
[extension results](generalization-study.md). Neither check independently validates
real production agent behavior.
