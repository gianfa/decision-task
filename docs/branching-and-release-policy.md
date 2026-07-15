# Branching and Release Policy

This project uses a simplified trunk-based development workflow.

The goal is to keep development fast, readable, and contributor-friendly without introducing unnecessary release bureaucracy.

- [Branching and Release Policy](#branching-and-release-policy)
  - [Branching Model](#branching-model)
  - [Working Branches](#working-branches)
  - [Pull Requests](#pull-requests)
  - [Commit Style](#commit-style)
  - [Versioning](#versioning)
  - [Version Bump Rules](#version-bump-rules)
  - [Release Process](#release-process)
  - [Changelog Policy](#changelog-policy)
  - [Generated Files](#generated-files)
  - [Main Branch Protection](#main-branch-protection)
  - [Contributor Policy](#contributor-policy)
  - [Release Stability](#release-stability)

## Branching Model

The repository has one permanent branch:

```txt
main
```

`main` is the canonical development branch and must always remain releasable.

A releasable `main` means:

- tests pass;
- examples are not knowingly broken;
- generated files are not committed;
- documentation is reasonably aligned with the current behavior;
- the GitHub Action can be used from a pinned version tag.

There is no `develop` branch.

There are no permanent `release/*` or `hotfix/*` branches by default.

## Working Branches

All changes should be developed in short-lived branches created from `main`.

Recommended branch prefixes:

```txt
feature/<short-name>
fix/<short-name>
docs/<short-name>
test/<short-name>
refactor/<short-name>
chore/<short-name>
experiment/<short-name>
```

Examples:

```txt
feature/openai-provider
fix/missing-evidence-files
docs/decision-schema
test/provider-contracts
refactor/config-loading
chore/remove-generated-files
experiment/policy-scoring
```

Branches should stay small and focused.

A branch should generally contain one logical change.

Experimental branches may be abandoned without merge.

## Pull Requests

All non-trivial changes should go through a Pull Request, even when opened by the maintainer.

Pull Requests are used as:

- review checkpoints;
- public project history;
- contributor discussion threads;
- release audit trail.

A Pull Request should include:

- a clear title;
- a short explanation of the change;
- relevant tests or a reason why tests are not needed;
- documentation updates when behavior changes.

Preferred merge strategy:

```txt
Squash and merge
```

After merge, the source branch should be deleted.

## Commit Style

Use concise conventional-style commit messages.

| Convention | When to use it | Expected project change |
| ---------- | -------------- | ----------------------- |
| feat | When introducing a new user-facing feature | **Minor** version bump (e.g. 0.1.0 → 0.2.0) |
| fix | When correcting a bug | **Patch** version bump (e.g. 0.1.0 → 0.1.1) |
| docs | Documentation-only changes | No semver change |
| test | Tests only | No semver change |
| refactor | Internal restructuring without behavior changes | No semver change |
| chore | Maintenance, cleanup, tooling | No semver change |
| ci | CI/CD configuration | No semver change |
| release | Release preparation | Depends on included changes; a tag is expected |

Examples:

```txt
feat: add Anthropic provider
fix: handle empty evidence sources
docs: clarify decision schema
test: add provider contract tests
refactor: split config parsing
chore: remove Python cache files
ci: add pytest workflow
release: prepare v0.1.0
```

Commit history should be useful, but not over-engineered.

Small imperfect commits are acceptable inside a branch; the final merge should be squashed into a clean commit.

## Versioning

This project follows Semantic Versioning (https://semver.org/).

Version format:

```txt
MAJOR.MINOR.PATCH
```

Git tags use a leading `v`.

## Version Bump Rules

- Patch: compatible fixes.
- Minor: new features or meaningful behavior changes.
- Major: breaking changes after `v1.0.0`.

Before `v1.0.0`, breaking changes should normally be released as a minor version and documented in the changelog.

## Release Process

1. Ensure `main` is clean and up to date.
2. Run the test suite.
3. Verify at least one real example workflow.
4. Update `decision-action/version.txt`.
5. Update `decision-action/CHANGELOG.md`.
6. Update documentation if needed.
7. Commit the release preparation.
8. Create an annotated Git tag.
9. Push the tag.
10. Create a GitHub Release.

```bash
git checkout main
git pull

pytest decision-action/tests

echo "0.1.0" > decision-action/version.txt

git add decision-action/version.txt decision-action/CHANGELOG.md README.md decision-action/README.md
git commit -m "release: prepare v0.1.0"

git tag -a v0.1.0 -m "v0.1.0"

git push origin main
git push origin v0.1.0
```

## Changelog Policy

Each release should have an entry in `decision-action/CHANGELOG.md`.

## Generated Files

Do not commit generated files such as:

```txt
__pycache__/
*.pyc
.pytest_cache/
.coverage
dist/
build/
*.egg-info/
```

## Main Branch Protection

Recommended:

- Require Pull Requests.
- Require status checks.
- Squash merge only.
- Delete merged branches.
- Disallow force pushes.

## Contributor Policy

External contributions are welcome.

Keep Pull Requests small, include tests for behavior changes, update documentation, and avoid unnecessary abstractions.

## Release Stability

`v1.0.0` requires:

- stable action inputs;
- stable action outputs;
- stable decision schema;
- documented provider behavior;
- passing tests;
- realistic working examples;
- clear documentation;
- changelog history.
