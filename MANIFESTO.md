# Beyond if: Semantic Decisions as Workflow Primitives

Software engineering excels at automating deterministic decisions. Compilers, type systems and CI pipelines evaluate predicates over structured data and reliably decide whether execution should continue.
Many development decisions, however, depend on semantic evidence rather than structured values. A pull request may satisfy every static check yet still require architectural review. A migration plan may exist but omit a rollback strategy. A test suite may pass while the implemented business rule is still wrong. In these cases, the missing operation is not computation but interpretation.
Existing workflows either defer these judgments to humans or hide them inside arbitrary LLM tasks. Neither makes the decision itself explicit.

This manifesto argues that **semantic predicates should become first-class control-flow primitives**. Just as an `if` evaluates structured conditions, a semantic `if` evaluates bounded evidence under explicit criteria and produces an auditable outcome that deterministic workflows can enforce.

## Principles

> A `decision` is a workflow primitive constrained by semantics

- **A decision must be bounded.** It must operate on explicitly declared evidence and produce only declared outcomes. A decision cannot expand its own scope.
- **A decision must be explainable.** Its outcome must be traceable to the evidence that was evaluated and the criteria that were applied.

- **A decision must be observable.** Every evaluation must leave an inspectable artifact containing its inputs, outcome, evidence references and execution metadata. Decisions should be debuggable after execution, not treated as opaque model calls.

- **A semantic predicate must be as narrow as possible.** It should answer exactly one operational question, avoiding broad or subjective judgments.
  - ✗ `if: the tests look good enough to continue`
  - ✓ `if: the failed tests correspond only to trivial, non-functional issues (e.g. typos or formatting)`

- **A decision must declare its evidence explicitly.** It should consume only the information required to answer the question, avoiding unnecessary context.
  - ✗ `source: repository/**`
  - ✓ `source: [tests.log, business_logic.py]`

- **A decision must produce a declared outcome.** Its result must map directly to deterministic control flow and correspond to a reproducible action.
  - ✓ `outcome: continue`
  - ✓ `outcome: request_review`
  - ✓ `outcome: reject`

- **A decision does not generate content; it evaluates a semantic predicate.** Its purpose is not to write code or produce free-form text, but to determine whether a semantic condition holds so that the runtime can take the appropriate branch.

- **A decision must fail explicitly.** Ambiguity, insufficient evidence and conflicting criteria are valid outcomes. A decision must never infer missing information or force a plausible answer. When a semantic predicate cannot be evaluated reliably, it should return an explicit outcome such as `unknown`, `insufficient_evidence` or `manual_review`.

## Priorities

- Use deterministic logic whenever possible.
- Constrain semantic judgment whenever necessary.
- Escalate only in proportion to risk.

## Benefits

- **Makes semantic control flow explicit.** Decisions become first-class workflow primitives instead of being hidden inside prompts, scripts or custom integrations.
- **Turns recurring human judgment into versioned policy.** Operational decisions become explicit, reviewable and reusable instead of remaining undocumented tribal knowledge.
- **Reduces low-risk manual interventions.** Bounded decisions automate routine reviews while preserving escalation paths for ambiguous or high-impact cases.
- **Separates semantic evaluation from deterministic enforcement.** A `decision` determines the outcome; the runtime executes the corresponding action.
- **Makes decision quality measurable.** Outcomes can be compared against human review, incidents or ground truth, enabling regression testing and continuous improvement.