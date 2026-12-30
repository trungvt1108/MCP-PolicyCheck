# Limitations

- The study uses scripted clean turns and simulated user confirmation. The
  mock can claim an operation succeeded after a refusal. State-based checks
  deliberately distinguish those observations. Changed planner behavior,
  adaptive LLM tool use and model variance are outside the experiment.
- Human-authored checks encode selected business facts and effects. Their
  quality determines what can be detected. A task may have unmodeled valid
  alternatives, and text checks have limited coverage for paraphrases.
- The restricted controls act only in the local fixture study. The results
  describe detector correctness on those interventions. They provide no
  estimate of prompt-injection resistance or production security.
- The evidence is redacted. Verification recounts outcomes and detects report
  drift. Rejudging a run requires the original fixture evidence.
- Latency combines local startup and tool execution under four-worker
  contention. This study does not isolate causal runtime overhead.
- Historical schema versions remain readable. The cross-bundle comparison is
  intentionally conservative when provenance, protocol or fixture fingerprints
  differ. A study reproduction in a different environment may generate an
  independently verifiable bundle and be ineligible for cross-bundle pairing.

- The extension fixture suite was designed to exercise supported operations.
  Its write-heavy composition changes the confirmation threshold outcome.
  Neither cohort is a representative random sample of MCP uses.
- Supported Python versions are 3.11–3.13. The CI matrix exercises Ubuntu and
  Windows, including installation outside the checkout. A passing fixture suite
  is not a production deployment assessment. See [release validation](test-report.md).


The public snapshot supports scripted clean scenarios. Legacy goal labels remain
in read-only evidence, and public fixture fingerprints change when historical
scenario text is redacted.
