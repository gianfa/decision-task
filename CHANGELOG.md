# Changelog

All notable changes to Decision Task will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] — 2026-07-08

### Added

- **Semantic conditional logic**: Evaluate user-declared cases based on evidence and LLM reasoning
- **GitHub Actions integration**: Composite action for native CI/CD workflows
- **Multiple execution modes**: `check` (validate) and `advisory` (dry-run)
- **Flexible evidence collection**: Glob patterns, git context, file contents with automatic truncation
- **Safe action declaration**: LLM never invents actions; user YAML declares all possible outcomes
- **Multiple output adapters**:
  - `continue`: Allow pipeline to proceed
  - `exit`: Terminate with specific code and message
  - `claudecode`: Route to Claude Code for auto-remediation
- **Offline mode**: Use `llm_provider: none` for deterministic case selection without LLM
- **Comprehensive YAML validation**: Structural validation with clear error messages
- **Structured output**: JSON + Markdown reports for auditability

### Known Limitations

- Evidence files > 200KB are silently skipped (prevents token explosion)
- Evidence excerpts truncated to 4000 characters per file (configurable in future)
- Offline mode selects only the `default` case (no local heuristics)
- No retry logic for transient API failures (manually retry workflow step)
- Anthropic API v1 hardcoded (migration path available on API deprecation)

### Performance

- Single evidence collection + LLM call per decision evaluation
- ~100-500ms for typical 10-20 case evaluations (Haiku model)
- ~2-3s for large evidence sets (100+KB collected)

---

## [0.1.1] — Planned

- [ ] Retry logic with exponential backoff for API transients
- [ ] Circuit breaker for repeated failures
- [ ] Custom evidence size limits (configurable via input)
- [ ] Interactive confirmation mode for critical decisions
- [ ] Structured JSON logging (log aggregation support)

## [0.2.0] — Planned

- [ ] Multi-provider support (OpenAI, Ollama)
- [ ] Dynamic risk level assessment (not hardcoded)
- [ ] Security audit trail (timestamp, actor, model version)
- [ ] Health check / diagnostic mode
- [ ] Performance metrics export (Prometheus format)
