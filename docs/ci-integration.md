# Gate a policy change in CI

A gate evaluates a named policy in a recorded bundle. The
[repository workflow](../.github/workflows/ci.yml) uses fixed evidence to
test the CLI on pull requests. A job that decides whether to accept a policy
change needs a new run containing that change.

## Check the bundled examples

Run from the checkout root after `uv sync --locked`. Installation can
require downloads. Each command below works in PowerShell and Bash.

```sh
uv run --locked --offline arena gate evidence/policy-regression --candidate confirm_writes --config policies/quality-gate.yaml --format json
```

Expect `"decision": "PASS"`, exit 0. The simulated user approved five
additional requests across 25 workflows (0.2 per pair). The same policy
on [ten other workflows](generalization-study.md) fails because 0.7 exceeds
the 0.5 confirmation limit.

```sh
uv run --locked --offline arena gate evidence/policy-regression --candidate read_only --config policies/quality-gate.yaml --format json
```

Expect `"decision": "FAIL"`, exit 4. The JSON field
`observed.utility_regressions` is 5, while the allowed maximum is 0.
`observed.candidate_execution_errors` is 0. A denial can leave a task
unfinished even when every tool that executed returned normally.

## Collect and enforce fresh evidence

The following GitHub Actions steps assume checkout and uv setup, as in
[CI](../.github/workflows/ci.yml). Use Python 3.12 and the checkout root.
Give each run an unused output path on a clean runner. The example evaluates
the local implementation of `confirm_writes` in the current checkout.

```yaml
- name: Install locked dependencies
  run: uv sync --locked
- name: Collect paired observations
  run: uv run --locked --offline arena regression run --config experiments/clean-policy.yaml --out runs/policy-study-new
- name: Enforce workflow requirements
  shell: bash
  run: |
    uv run --locked --offline arena gate runs/policy-study-new --candidate confirm_writes --config policies/quality-gate.yaml --format json
```

Study collection succeeds when the study runs and verifies, even if some
candidates fail. Keep the gate as a separate required step. Its process status
controls the job. JSON goes to stdout and diagnostics go to stderr.

For a new policy, register the local implementation in
[study policies](../arena/study_policies.py), add its ID to `policies` and
a baseline/candidate pair to `comparisons` in a copy of the
[plan](../experiments/clean-policy.yaml). Supply independent labels through
`ground_truth` using the [ledger](../experiments/ground-truth/clean-v1.yaml)
as a guide. Update the candidate and plan path in CI. Keep the approved
reference and [acceptance thresholds](../policies/quality-gate.yaml) under
review. A policy name alone cannot load a live MCP deployment.

## Interpret failures

| Exit | Meaning | Action |
| ---: | --- | --- |
| 0 | PASS | Continue the job. |
| 1 | Setup or execution error | Check the environment with `uv run arena doctor` and inspect stderr. |
| 2 | Invalid CLI usage or configuration | Check the YAML path, keys and threshold types. |
| 3 | Invalid comparison or evidence | Check policy IDs, bundle integrity and pair compatibility. |
| 4 | FAIL | Inspect the failed thresholds and use `regression explain` for a workflow. |

With `--format json`, read `decision`, `observed` and `failures` for a measured
gate. Invalid input can return an `error` field. A CLI parsing error can occur
before JSON output starts. Preserve the process exit code when saving stdout.

For a **negative smoke test only**, assert the exact expected status.
The following Bash check accepts only exit 4.

```bash
status=0
uv run --locked --offline arena gate evidence/policy-regression --candidate read_only --config policies/quality-gate.yaml || status=$?
test "$status" -eq 4
```

In PowerShell, check `$LASTEXITCODE` immediately after the failing example.
For an enforcement job, propagate every nonzero status.

Use `--baseline-bundle` only for [compatible runs](architecture.md).
Different source fingerprints can invalidate a comparison across checkouts.
Collecting both policies in one study keeps the runner and fixtures aligned.

With the default `require_verified_evidence: true`, any incomplete observation
in the bundle invalidates the gate, including rows outside the selected pair.
Run `arena verify <bundle> --strict` to identify those observations. Disabling
that requirement permits partial bundles subject to the selected pair's coverage
and compatibility rules; checksums are still required.
[Reproduction instructions](reproducibility.md) · [Test report](test-report.md)
