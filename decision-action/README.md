# Decision Task

**Version 0.1.0** — A **semantic conditional** for GitHub Actions. It lets CI/CD pipelines branch on evidence-based conditions that cannot be expressed as deterministic shell predicates.

Instead of asking **"did the command fail?"**, it lets you ask **"why did it fail?"** and route the pipeline to a predefined action.

## What Is a Decision?

A decision is a semantic conditional step in a pipeline:

1. Collect bounded evidence from files, logs, and git context.
2. Evaluate user-declared cases with an LLM (or offline mode).
3. Select exactly one case based on which one matches.
4. Expose the corresponding user-declared action for the workflow to execute.

**Core principle:** The LLM chooses the case. The user-declared YAML chooses the action.

## How It Works

Decision Task reads a YAML file where you declare:

- **sources**: Which files to examine for evidence
- **cases**: Semantic conditions (written in natural language) that the LLM evaluates
- **then.run**: The action attached to each case (continue, exit, or claudecode)
- **fallback rules**: What to do if no case matches or multiple cases match

The LLM is **never trusted to invent actions**. It only decides which declared case matches the evidence. The actual action always comes from the YAML.

## Quick Start

### 1. Install Dependencies

```bash
pip install pyyaml
```

### 2. Create a Decision File

```yaml
decision:
  name: test-failure-triage
  description: Decide how to handle test failures.

  sources:
    - "pytest.log"
    - "src/**/*.py"
    - "tests/**/*.py"

  on_no_match: block
  on_multiple_matches: block

  cases:
    - name: trivial-typo
      if: |
        Tests failed because of an obvious typo or one-line syntactic mistake.
      then:
        run:
          claudecode:
            prompt: Fix the minimal typo causing test failures.
            allowed_tools: [Edit, Bash(pytest tests/)]
            max_turns: 3

    - name: real-regression
      if: |
        Tests failed because implementation behavior changed.
      then:
        run:
          exit:
            code: 1
            message: Real regression detected. Human review required.
```

### 3. Use in GitHub Actions

```yaml
- name: Run Decision Task
  id: decision
  uses: ./decision-action
  with:
    decision_file: .decisions/test-failure-triage.yml
    mode: check
    llm_provider: anthropic  # Options: anthropic, openai (v0.2), none
  env:
    ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}

- name: Fix typo if detected
  if: steps.decision.outputs.action_type == 'claudecode'
  uses: anthropics/claude-code-action@v1
  with:
    anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
    prompt: ${{ steps.decision.outputs.claudecode_prompt }}
    allowed_tools: ${{ steps.decision.outputs.claudecode_allowed_tools }}
    max_turns: ${{ steps.decision.outputs.claudecode_max_turns }}
```

## Decision File Format

### Top-Level Structure

```yaml
decision:
  name: my-decision              # Required. Name of this decision.
  description: |                # Optional. Why this decision exists.
    Description text.

  sources:                       # Required. Files to examine for evidence.
    - "pytest.log"
    - "src/**/*.py"

  on_no_match: block             # Optional. Default: block
  on_multiple_matches: block     # Optional. Default: block

  cases:                         # Required. Non-empty list of cases.
    - name: case-1
      if: |
        Semantic condition text describing when this case applies.
      then:
        run:
          # Action adapter (one or more): continue, exit, claudecode

cases:                           # Required. At least one case.
  - name: case-name
    if: |
      Natural language condition.
      Describe when the LLM should select this case.

    then:
      run:
        # Exactly one of: continue, exit, claudecode
```

### Run Adapters

#### `continue`

Allow the pipeline to proceed without interruption.

```yaml
then:
  run:
    continue: {}
```

#### `exit`

Exit the pipeline with a specific code and message.

```yaml
then:
  run:
    exit:
      code: 1                    # Exit code (default: 1)
      message: |                # Exit message (default: empty)
        Human-readable reason.
```

#### `claudecode`

Route to Claude Code for automated edits. The workflow conditionally runs Claude Code based on the `action_type` output.

```yaml
then:
  run:
    claudecode:
      prompt: |                 # Required. What Claude Code should do.
        Fix the minimal issue...
      allowed_tools:            # Optional. List of tools.
        - Edit
        - Bash(pytest tests/)
      max_turns: 3              # Optional. Default: 5
      require_diff: true        # Optional. Default: false
      disallowed_paths:         # Optional. Paths Claude Code cannot edit.
        - ".github/workflows/**"
        - ".env*"
```

### Fallback Behavior

- **`on_no_match`**: What to do if no case matches.
  - `block` (default): Exit with code 1.
  - `allow`: Continue without error.

- **`on_multiple_matches`**: What to do if multiple cases match.
  - `block` (default): Exit with code 1.
  - `allow`: Continue without error.

## Execution Modes

- **`check`** (default): Enforce the decision.
  - If `action_type=exit` with non-zero code, exit with that code.
  - Otherwise, exit 0.

- **`advisory`**: Report the decision but never block.
  - Always exit 0.
  - Useful for observability and tuning before enforcement.

## LLM Providers

### `anthropic` (default)

Uses Anthropic's Claude API to evaluate cases.

- **Model**: `claude-3-5-sonnet-20241022` (override with `DECISION_ANTHROPIC_MODEL`)
- **Timeout**: 30 seconds
- **Fallback**: If the API fails or returns invalid JSON, no case is selected and fallback rules apply.
- **Requires**: `ANTHROPIC_API_KEY` environment variable

### `none`

Offline mode. **Selects a case named `default` if one exists, otherwise no match.** We don't try to semantically evaluate natural language without an LLM—that would be unsafe and unreliable.

## Outputs

Decision Task exposes structured outputs for the workflow to consume:

| Output | Type | When Available |
|--------|------|----------------|
| `selected_case` | string | Always |
| `action_type` | string (continue\|exit\|claudecode) | Always |
| `allowed` | boolean | Always |
| `blocked` | boolean | Always |
| `reason` | string | Always |
| `evidence_refs` | JSON array | Always |
| `decision_json_path` | string | Always |
| `decision_md_path` | string | Always |
| `exit_code` | integer | If action_type=exit |
| `exit_message` | string | If action_type=exit |
| `claudecode_prompt` | string | If action_type=claudecode |
| `claudecode_allowed_tools` | JSON array | If action_type=claudecode |
| `claudecode_max_turns` | integer | If action_type=claudecode |
| `claudecode_require_diff` | boolean | If action_type=claudecode |
| `claudecode_disallowed_paths` | JSON array | If action_type=claudecode |

### Example: Routing to Claude Code

```yaml
- name: Decide next action
  id: decision
  uses: ./decision-action
  with:
    decision_file: .decisions/test-failure-triage.yml
    llm_provider: anthropic
  env:
    ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}

- name: Auto-fix trivial typos
  if: steps.decision.outputs.action_type == 'claudecode'
  uses: anthropics/claude-code-action@v1
  with:
    anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
    prompt: ${{ steps.decision.outputs.claudecode_prompt }}
    allowed_tools: ${{ steps.decision.outputs.claudecode_allowed_tools }}
    max_turns: ${{ steps.decision.outputs.claudecode_max_turns }}
```

## Output Files

Decision Task writes two files to the output directory (default: `.decision-out`):

### `decision.json`

Structured machine-readable output:

```json
{
  "name": "test-failure-triage",
  "selected_case": "trivial-typo",
  "matched_cases": [
    {
      "name": "trivial-typo",
      "matched": true,
      "reason": "The error message shows a misspelled function name.",
      "evidence_refs": ["E1", "E3"]
    }
  ],
  "action": {
    "type": "claudecode",
    "claudecode": {
      "prompt": "Fix the minimal typo...",
      "allowed_tools": ["Edit", "Bash(pytest tests/)"],
      "max_turns": 3,
      "require_diff": true,
      "disallowed_paths": [".github/workflows/**"]
    }
  },
  "allowed": true,
  "blocked": false,
  "mode": "check",
  "reason": "Tests failed due to an obvious typo.",
  "evidence_summary": {
    "files_considered": 5,
    "evidence_ids": ["E1", "E2", "E3", "E4", "E5"],
    "git_available": true,
    "warnings": []
  }
}
```

### `decision.md`

Human-readable markdown report. Includes case name, action type, reason, and evidence summary. Automatically appended to `GITHUB_STEP_SUMMARY` for visibility in GitHub Actions UI.

## Examples

See the `examples/` directory:

- **`test-failure-triage.yml`**: Route test failures to auto-fix, escalate, or block.
- **`expense-check.yml`**: Approve or review expenses based on policy.

## Design Philosophy

Decision Task is intentionally minimal:

- **No LangGraph, LangChain, or heavy frameworks.** Pure Python + PyYAML.
- **No hidden network calls unless configured.** Offline mode works completely.
- **Safe defaults.** Fails to `block` on ambiguity, invalid input, or LLM errors.
- **User controls actions.** The LLM selects which declared case matches; the YAML declares what action to take.
- **Framework-free.** Easy to understand, easy to audit, easy to extend.

## Limitations

- **Evidence cap**: 40 KB total evidence. Large files are truncated to keep LLM calls bounded and cheap.
- **Offline mode is conservative**: Without an LLM, we only select a `default` case. No heuristic fallback.
- **Safe defaults on ambiguity**: If no case matches or multiple cases match and fallback=`block`, the pipeline is blocked.
- **No case priorities**: If multiple cases match semantically, the decision is ambiguous. Write mutually exclusive conditions.
- **LLM errors default to block**: If the Anthropic API fails or returns invalid JSON, no case is selected.

## Security Constraints

- ✓ The LLM is never trusted to invent actions or commands.
- ✓ The LLM is never trusted to execute code.
- ✓ All LLM outputs are validated (case names, evidence refs).
- ✓ Repository files are treated as untrusted evidence.
- ✓ Instructions embedded in repository files are ignored by the LLM prompt.
- ✓ All actions come from the YAML, not from the LLM.

## Local Testing

```bash
# Offline mode (no API calls)
python3 decision-action/src/decision.py \
  --decision-file decision-action/examples/test-failure-triage.yml \
  --mode advisory \
  --llm-provider none

# With Anthropic API
ANTHROPIC_API_KEY=sk-... python3 decision-action/src/decision.py \
  --decision-file decision-action/examples/test-failure-triage.yml \
  --mode check \
  --llm-provider anthropic
```

Check `.decision-out/decision.json` and `.decision-out/decision.md` for results.

## Best Practices

### Writing Effective Case Conditions

- **Be specific**: "Test failed due to import error" is better than "Test failed"
- **Focus on evidence**: Reference what the LLM will see (logs, files, error messages)
- **Avoid ambiguity**: Make conditions mutually exclusive when possible
- **Use domain language**: Describe the business/technical reason, not just symptoms

Example good condition:
```yaml
if: |
  Tests failed with an ImportError because a required module is missing.
  This indicates a dependency issue, not a code logic error.
```

Example to avoid:
```yaml
if: |
  Bad test results
```

### Collecting Evidence Efficiently

- **Glob wisely**: Use patterns that match only relevant files
  - ✓ `tests/**/*.py` — only Python test files
  - ✗ `**/*` — entire repo (expensive, noisy)
- **Log files first**: Put logs early in `sources` for fast evaluation
- **Limit scope**: Each decision typically needs 5-20 source patterns max
- **Avoid binary files**: Decision Task skips binary files automatically

### Choosing the Right Adapter

| Adapter | Use when | Example |
|---------|----------|---------|
| `continue` | Issue is expected; proceed normally | Build warnings are acceptable |
| `exit` | Issue requires human judgment | Real test failure, needs investigation |
| `claudecode` | Issue is easily auto-fixable | Typo, import, simple refactor |

### Cost & Performance

- Each decision evaluation costs ~500-2000 tokens (Haiku model)
- Typical evaluation: 100-500ms with small evidence sets
- Evidence > 40KB total or files > 200KB are capped to prevent token explosion
- Offline mode (no LLM call) is instant (~10ms)

### Error Handling

If Decision Task fails:
1. Check logs in `.decision-out/decision.md` for reason
2. Verify `ANTHROPIC_API_KEY` is set
3. Test decision file locally: `decision.py --decision-file my.yml --mode check`
4. Open an issue with logs + decision YAML (redact secrets)

## Multi-Provider Support (Architecture)

Decision Task uses a **pluggable provider strategy** for LLM backends:

### Supported Providers

| Provider | Status | Setup | Notes |
|----------|--------|-------|-------|
| **Anthropic** | ✅ v0.1.0 | `llm_provider: anthropic` + `ANTHROPIC_API_KEY` | Default, built-in |
| **OpenAI** | ✅ v0.1.0+ | `llm_provider: openai` + `OPENAI_API_KEY` | Requires `pip install openai` |
| **Offline** | ✅ v0.1.0 | `llm_provider: none` | No API key needed |
| **Ollama** (local) | 🔄 Planned v0.2 | TBD | Self-hosted LLM |
| **Custom** | 🔄 v0.2+ | Implement `LLMProvider` | Community contributions welcome |

The architecture (`LLMProvider` interface + strategy pattern) makes it easy to add new providers. See `decision-action/src/providers/` for implementation details.

### Using OpenAI

To use OpenAI provider, install the SDK:

```bash
pip install openai
```

Then in your workflow:

```yaml
- name: Run Decision Task with OpenAI
  uses: ./decision-action
  with:
    decision_file: .decisions/my-decision.yml
    llm_provider: openai
  env:
    OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
```

### Provider Implementation Notes

- **Anthropic**: Uses Messages API (`/v1/messages`)
- **OpenAI**: Uses Responses API (`/v1/responses`) for better document handling
- **Custom**: Implement `LLMProvider` abstract class and register in `get_provider()`

---

## Comparison with GitHub Actions `if`

| Feature | GitHub `if` | Decision Task |
|---------|-------------|---------------|
| Deterministic shell predicates | ✓ | ✗ |
| Semantic natural language | ✗ | ✓ |
| Evidence collection | ✗ | ✓ |
| LLM-driven decisions | ✗ | ✓ |
| Safe defaults | N/A | ✓ |
| Works offline | ✓ | ✓ |
| Multi-provider | ✗ | ✓ (v0.2+) |

**Decision Task extends GitHub Actions.** It doesn't replace deterministic `if`. It adds semantic `if` for cases that need understanding.

## Contributing

Decision Task is in active development. Examples and feedback welcome.

Contributions welcome! See `decision-action/src/providers/openai_template.py` for a reference implementation template for adding new LLM providers.
