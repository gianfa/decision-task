# Branching and Versioning Policy

This project uses trunk-based development with automated releases via [Google Release Please](https://github.com/googleapis/release-please), following the [SemVer](https://semver.org/).

- [Branching and Versioning Policy](#branching-and-versioning-policy)
  - [Branching](#branching)
  - [Pull Requests](#pull-requests)
    - [Title](#title)
    - [Body](#body)
  - [Commit and PR Types](#commit-and-pr-types)
    - [Development commits](#development-commits)
  - [Public Contract](#public-contract)
  - [Versioning](#versioning)
  - [Release Process](#release-process)
  - [Release PR Review](#release-pr-review)
  - [Changelog](#changelog)
  - [Major Tags](#major-tags)
  - [Contributor Checklist](#contributor-checklist)

## Branching

`main` is the only permanent branch and must remain releasable.

Create short-lived branches from the latest `main`:

```text
feat/<short-name>
fix/<short-name>
docs/<short-name>
test/<short-name>
refactor/<short-name>
chore/<short-name>
```

Example:

```bash
git switch main
git pull --ff-only
git switch -c feat/decision-schema
```

Keep each branch focused on one logical change. Delete it after merging.

There are no permanent `develop`, `release/*`, or `hotfix/*` branches.

## Pull Requests

All changes must go through a Pull Request.

### Title

Because the squash commit is derived from the PR title, PR titles must follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/):

```text
<type>(optional-scope): <description>
```

Examples:

```text
feat: add decision schema validation
fix(openai): reject undeclared outcomes
docs: document evidence resolution
test: add provider contract tests
```

The commit message influences the software release cycle, and therefore the title does as well. For more details, please read [Commit and PR Types](#commit-and-pr-types) section below.

### Body

A PR must:

- explain what changes and why;
- include tests for behavioral changes;
- update documentation when the public contract changes;
- pass all required CI checks;
- avoid unrelated refactoring.

Use **Squash and merge**.

## Commit and PR Types

The commit message influences the software release cycle.
The table below summarizes the expected impact of each commit type.  
`Type` refers to the conventional commit category, `Meaning` describes the purpose of the change, and `Release effect` indicates how the version is affected according to semantic versioning.

| Type       | Meaning                                         | Release effect          |
| ---------- | ----------------------------------------------- | ----------------------- |
| `feat`     | Backward-compatible functionality               | Minor                   |
| `fix`      | Backward-compatible correction                  | Patch                   |
| `perf`     | Backward-compatible performance improvement     | Patch                   |
| `docs`     | Documentation only                              | None                    |
| `test`     | Tests only                                      | None                    |
| `refactor` | Internal change without public behavior changes | None                    |
| `ci`       | CI configuration                                | None                    |
| `build`    | Build or dependency changes                     | None unless user-facing |
| `chore`    | Repository maintenance                          | None                    |

Breaking changes must use either:

```text
feat!: change decision outcome contract
```

or:

```text
BREAKING CHANGE: description of the incompatibility
```

### Development commits

Only the commit that reaches `main` influences the release process.

Since this project uses **Squash and merge** on PR, commits made during development are squashed into a single commit whose message is derived from the Pull Request title. Therefore, intermediate commits are free to evolve during development.

If possible, avoid using release‑relevant conventional commit types (e.g., `feat`, `fix`, etc.) for development‑stage commits to prevent confusion. A better choice during ongoing work is to use `wip` or `chore`.

## Public Contract

Semantic versioning applies to the externally observable contract of the GitHub Action, including:

- inputs and outputs in `action.yml`;
- `.decisions/*.yml` schema;
- outcome semantics;
- evidence resolution rules;
- provider configuration;
- generated decision artifacts;
- failure and fallback behavior.

Internal refactoring does not require a release unless it changes this contract.

## Versioning

Versions follow [Semantic Versioning](https://semver.org/):

```text
MAJOR.MINOR.PATCH
```

Examples:

```text
v0.4.2
v1.0.0
v1.1.0
```

Rules:

- **Patch**: compatible bug fix.
- **Minor**: compatible feature or meaningful new behavior.
- **Major**: incompatible public-contract change.

Before `v1.0.0`, the API is unstable:

- compatible fixes increment `PATCH`;
- new features and breaking changes increment `MINOR`;
- every breaking change must be explicitly documented.

## Release Process

Releases are managed by [Release Please](https://github.com/googleapis/release-please).

Contributors do not manually edit version metadata, create release commits, or create version tags.

The process is:

1. Conventional Commit PRs are merged into `main`.
2. Release Please creates or updates a release PR.
3. The release PR contains the version bump and `CHANGELOG.md` update.
4. A maintainer verifies and merges the release PR.
5. Automation creates the immutable version tag and GitHub Release.
6. The major alias tag is updated by the dedicated workflow.

Example:

```text
v1.3.2   immutable release tag
v1       moving major alias
```

Consumers should prefer:

```yaml
uses: gianfa/decision-task@v1
```

Security-sensitive environments should pin the full commit SHA:

```yaml
uses: gianfa/decision-task@<commit-sha>
```

GitHub documents the recommended version-tag strategy for actions in [Managing custom actions](https://docs.github.com/en/actions/how-tos/create-and-publish-actions/manage-custom-actions).

## Release PR Review

Before merging a release PR, verify:

- required CI checks pass;
- the proposed version is correct;
- the changelog describes user-visible changes;
- breaking changes are clearly marked;
- examples remain valid;
- `action.yml` references committed runtime files;
- the release does not include generated or local files.

The release PR must not contain unrelated development changes.

## Changelog

`CHANGELOG.md` is generated and maintained by Release Please.

Do not manually add routine entries outside the release PR. Fix incorrect release notes by correcting commit or PR metadata before merging the release.

## Major Tags

Full version tags such as `v1.3.2` must never be moved or overwritten.

Major aliases such as `v1` intentionally move to the latest compatible release.

Updating a major alias must happen only after the corresponding release succeeds.

## Contributor Checklist

```text
[ ] Branch created from current main
[ ] PR title follows Conventional Commits
[ ] Change is focused
[ ] Tests added or updated
[ ] Public documentation updated
[ ] No generated, local, or secret files committed
[ ] CI passes
```
