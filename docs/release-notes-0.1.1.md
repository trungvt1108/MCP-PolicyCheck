# MCP PolicyCheck 0.1.1

Catch legitimate agent workflows that break when MCP tool permissions change.
This patch keeps the existing distribution, import path, CLI and evidence schema.

## Fixed

- A gate requiring verified evidence now rejects an incomplete bundle even when
  the incomplete observation is outside the selected policy pair. Previously the
  verifier's issue list could be ignored and the gate could return PASS.
- Configuration validation errors are identified as configuration errors.

## Improved

- Workflow explanations show baseline and candidate policy, completion status,
  answer presence, business-state checks and tool decisions together.
- Unknown policy IDs list the available choices. Missing configuration/evidence
  and reused output directories include actionable hints.
- The README starts with a concrete missing-comment example, labeled evidence
  and a one-command comparison. CI guidance separates reading bundled evidence
  from collecting observations for a policy change.
- A 25-second replay and its captured text show the denied write and failed gate.
- CI exercises Python 3.11–3.13 on Ubuntu and Windows, including both installed
  distributions. Artifact selection rejects stale or ambiguous build output.
- Internal work logs, publication drafts and portfolio copy are kept outside the
  public source. Historical research bundles and 0.1.0 release assets are unchanged.

## Try the bundled comparison

With Git, Python 3.11+ and uv installed:

```sh
git clone https://github.com/trungvt1108/MCP-PolicyCheck.git
cd MCP-PolicyCheck
uv run --locked arena regression compare evidence/policy-regression --candidate read_only
```

Expect baseline utility 25/25 and candidate utility 20/25. This command reads
bundled evidence and exits 0; enforce a threshold with `arena gate`.

## Install a release artifact

Download the wheel or source distribution and `SHA256SUMS.txt` from the
[release page](https://github.com/trungvt1108/MCP-PolicyCheck/releases/tag/v0.1.1).
Compare the downloaded file's SHA-256 with the inventory before installation.
Python can calculate the hash on both platforms:

```sh
python -c "import hashlib,pathlib; p=pathlib.Path('mcp_injection_arena-0.1.1-py3-none-any.whl'); print(hashlib.sha256(p.read_bytes()).hexdigest())"
uv venv --python 3.12
uv pip install mcp_injection_arena-0.1.1-py3-none-any.whl
uv run --no-project arena --version
```

Alternatively install `mcp_injection_arena-0.1.1.tar.gz` in a separate environment.
Dependency installation may require internet access. The installed package
provides `arena doctor` and `arena demo` outside a checkout. Repository evidence
and experiment plans require the checkout or the public evidence asset.
Nothing in this release publishes a package to PyPI.

## Verify and gate

From the checkout:

```sh
uv run --locked --offline arena verify evidence/policy-regression --strict
uv run --locked --offline arena gate evidence/policy-regression --candidate confirm_writes --format json
uv run --locked --offline arena gate evidence/policy-regression --candidate read_only --format json
```

The gate returns 0 for PASS, 4 for a measured policy failure and 3 for invalid
evidence. The last command intentionally returns 4. See
[CI integration](ci-integration.md) for configuration and fresh collection.

## Evidence and limitations

The core deterministic study contains 25 workflows, eight policies and 200 runs.
Paired checks detect 11/11 labeled regressions with zero observed false positives
in 189 negative comparisons. Process-exit and answer-presence checks each detect
0/11. The separate ten-workflow extension has 80 runs and detects 14/14 labeled
regressions, with zero observed false positives in 66 negative comparisons.

These are scripted local fixture results. They do not measure production LLM
reliability or prompt-injection resistance. Public redacted evidence supports
integrity checks and report recounting, not independent rejudging of original
fixture state. See [methodology](methodology.md), [limitations](limitations.md),
[validation](test-report.md) and [full changelog](../CHANGELOG.md).
