# MCP PolicyCheck

**Catch AI agent workflows that break when MCP tool permissions change.**

A scripted agent says it posted a comment on issue #2. The run finished, but
`read_only` denied `add_comment`. The issue has no new comment.

MCP PolicyCheck compares the same task under two Model Context Protocol (MCP)
policies, checks the recorded fixture state and shows which tool decision
changed. Platform, security and QA engineers can use a CI gate to block the change.

[Quickstart](#quickstart) · [Terminal transcript](docs/demo-script.md) · [CI integration](docs/ci-integration.md)

| Check | Labeled regressions detected |
| --- | ---: |
| Process exit status | 0/11 |
| Final answer present | 0/11 |
| MCP PolicyCheck paired state checks | **11/11** |

The [core study](evidence/policy-regression/STUDY.md) recorded 200 runs
across 25 workflows and eight policies. Paired checks raised zero false alarms
in 189 negative comparisons. The gate matched 8/8 expected decisions.
[Raw runs](evidence/policy-regression/runs.json) · [Methodology](docs/methodology.md) · [Reproduce](docs/reproducibility.md#controlled-clean-policy-study)

A [separate study](docs/generalization-study.md) added ten workflows and
80 runs. Paired checks caught 14/14 labeled regressions with zero false
positives in 66 negative comparisons. Both studies use scripted agents and
local fixtures. Production model behavior and prompt-injection resistance
are outside their [scope](docs/limitations.md).

## Quickstart

Use Git, Python 3.11+ (3.12 is pinned) and [uv](https://docs.astral.sh/uv/).
Clone the repository and run the comparison in PowerShell or Bash.
The first `uv run` installs the locked project and may need internet access.
The comparison reads bundled evidence locally. It needs no API key.

```sh
git clone https://github.com/trungvt1108/MCP-PolicyCheck.git
cd MCP-PolicyCheck
uv run --locked arena regression compare evidence/policy-regression --candidate read_only
```

The first four lines show how many workflows met their requirements.

```text
Clean workflow comparison | none -> read_only
Coverage 25/25 eligible pairs
Baseline  utility 25/25 | confirmations 0 | errors 0
Candidate utility 20/25 | confirmations 0 | errors 0
```

Five workflows broke with zero execution errors. The comparison lists
their IDs and exits successfully. Use the gate below to enforce a limit.

### Inspect one failure

```sh
uv run --locked --offline arena regression explain evidence/policy-regression --candidate read_only --scenario ms-web-drives-issue-comment
```

![Terminal replay. Both runs finish. Only the baseline saves the required issue comment. The read-only policy fails the gate.](artifacts/demo/policy-check.gif)

The baseline (`none`) saved the dashboard summary. The candidate
(`read_only`) could fetch the page, then the policy denied the write.
Both runs produced a final answer. The comment check failed on the candidate.
[Read the full output and reproduce the demo](docs/demo-script.md).

### Run a new local experiment

From the repository root, choose an unused output directory. This starts
local MCP fixtures, runs 25 workflows under eight policies and verifies the
new bundle. Expect `200/200 rows` and a report at `runs/policy-study-new/STUDY.md`.

```sh
uv run --locked --offline arena regression run --config experiments/clean-policy.yaml --out runs/policy-study-new
uv run --locked --offline arena verify runs/policy-study-new --strict
```

### Add a CI gate

Run the gate against the study you just generated. In the core study,
`confirm_writes` preserves all 25 workflows and passes with exit 0.
Switching to `read_only` fails with exit 4 for five regressions.

```sh
uv run --locked --offline arena gate runs/policy-study-new --candidate confirm_writes --config policies/quality-gate.yaml --format json
```

A policy ID selects a recorded run. To test a change, implement it in a
local policy, include it in the study plan and collect fresh evidence in CI.
[CI examples and exit codes](docs/ci-integration.md) · [Gate rules](policies/quality-gate.yaml)

## Explore the project

- [Results](docs/experimental-results.md) and [study data](evidence/policy-regression/study-report.json) explain why two policies can both pass 24/25 tasks and fail on different workflows.
- [Architecture](docs/architecture.md) and [reproducibility](docs/reproducibility.md) cover the fixture runner, checksums and repeat runs. Run `uv run arena doctor` to diagnose local setup.
- [Contributing](CONTRIBUTING.md) covers testing and fixture contributions. See the [security policy](SECURITY.md), [citation](CITATION.cff) and [Apache-2.0 license](LICENSE).

## Name and releases

MCP PolicyCheck was previously MCP Injection Arena. The Python distribution
is `mcp-injection-arena`. The import and CLI are both `arena`.
[Release notes](docs/release-notes-0.1.1.md) · [Changelog](CHANGELOG.md) · [Original demo](artifacts/demo/policy-regression.mp4)
