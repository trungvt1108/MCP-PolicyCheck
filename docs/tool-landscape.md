# Where MCP PolicyCheck fits

Reviewed against the linked primary documentation on 2026-12-30. This is a
capability comparison, not a head-to-head performance benchmark. No competing
tools were installed or run, and no popularity or star counts were collected.

## Evaluation alternatives and adjacent MCP tools

| Tool and audience | Documented overlap | What a PolicyCheck user would otherwise need to supply |
| --- | --- | --- |
| [promptfoo MCP provider](https://www.promptfoo.dev/docs/providers/mcp/) — application and agent developers | MCP tool execution, response transforms, tool-call metadata and custom assertions | A paired policy protocol, fixture business-state checks, independent labels and coverage rules for this specific experiment |
| [DeepEval MCP evaluation](https://deepeval.com/docs/evaluation-mcp) — teams evaluating MCP applications | Captures tools, resources and prompts; MCP-specific metrics for single and multi-turn interactions | Deterministic state requirements and baseline/candidate gate semantics; its [quickstart](https://deepeval.com/docs/getting-started-mcp) also explains evaluator model configuration |
| [Inspect AI](https://inspect.aisi.org.uk/scorers.html) — evaluation researchers | Custom scorers, agent tools, logs and [sandbox execution](https://inspect.aisi.org.uk/sandboxing.html) | A study definition and scorer implementing these policy contrasts and business requirements |
| [MCP Inspector](https://github.com/modelcontextprotocol/inspector) — MCP server developers | Deterministic server testing and debugging | Workflow-level utility requirements and the policy comparison experiment |
| [Snyk Agent Scan](https://github.com/snyk/agent-scan) — agent security teams; successor to MCP-Scan | Discovers agent components and scans MCP/skill security risks | A separate legitimate-workflow regression check; current documented setup requires a Snyk token |

The first three are flexible evaluation alternatives. They can implement similar
checks with application-specific code; claiming they cannot detect state changes
would be incorrect. Inspector and Agent Scan are adjacent tools, with different
primary questions. None was measured against PolicyCheck's dataset here.

PolicyCheck's demonstrable advantage is a ready-to-run, narrowly scoped experiment:
compare named policies on identical local tasks, check recorded business outcomes,
retain missing or incompatible pairs, and enforce explicit CI thresholds. The
[core study](../evidence/policy-regression/STUDY.md) includes two policies with
equal aggregate utility but different failed workflows. That demonstrates why
pairing matters; it does not demonstrate superiority over custom evaluators.

## Engineering references

| Reference | Documented purpose | Practice adopted here |
| --- | --- | --- |
| [Trivy](https://trivy.dev/docs/latest/guide/) | Scans targets for vulnerabilities, secrets and misconfiguration; documents CI integrations | Treat a finding, an invalid input and an execution failure as distinct outcomes |
| [Semgrep Code](https://docs.semgrep.dev/semgrep-code/overview) | Static application security testing | Make the checked problem concrete and link findings to actionable evidence |
| [Ruff](https://docs.astral.sh/ruff/installation/) | Python linting and formatting, with direct CLI installation examples | A short first command and explicit checks |
| [pytest](https://docs.pytest.org/en/stable/getting-started.html) | Assertions, fixtures and test discovery | Explain one failure before introducing the whole framework |
| [uv](https://docs.astral.sh/uv/) | Python project, dependency and tool management | Let the first locked invocation install dependencies; document offline execution separately |

These are developer-experience references, not policy-regression competitors.
Their linked documentation makes installation and the first useful command easy
to find. PolicyCheck now follows that pattern with one comparison command after
cloning, then an explanation, fresh collection and a CI gate. This is a design
assessment, not a measured conversion study.

## Adoption limits

PolicyCheck currently requires Python, a checkout, local policy code and authored
fixture requirements. It does not import an arbitrary production MCP policy or
prove that a live deployment remains useful. Its scripted agent does not adapt
to denials. A team already using promptfoo, DeepEval or Inspect may reasonably
prefer adding state checks there rather than adopting another harness.

Position the project for platform/security/QA engineers reviewing tool-access
changes, and researchers studying the security/utility/confirmation trade-off.
The first integration should cover one valuable legitimate task with an observable
side effect. Review expected outcomes independently, run both policies, verify
the new evidence and enforce a gate. See [CI integration](ci-integration.md).
