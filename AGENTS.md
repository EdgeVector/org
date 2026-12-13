## Keep generated output out of Git

- Do not commit raw logs, samples, request/reply dumps, generated receipts, or build artifacts.
- The CI summary and artifacts are the validation record. Link the run in the PR.
- Keep secrets out of all output.
- The required `generated-evidence` check enforces this
  ([policy](https://github.com/EdgeVector/.github/tree/main/generated-evidence)).

## No tests

This repository has no test suite. Do not write, add, or restore tests or test
coverage requirements. Use the non-test build, format, lint, secret and
deployment checks.

# Org App — Agent Instructions

The registry app is the Python launcher at `src/org`. Its only app
dependency is People. Keep People as the owner of database bindings and use
its installed `db app-binding` command for lookup. Required CI runs the
launcher with People and stock Brain on a generated loopback session.
The registry app declares `"app_api_version": 3` and requires People 3.0.0 or
later in the stable 3.x series (`^3.0.0`),
on a LastDB node that speaks the strict API contract (API 67, app API 3,
LastDB SDK 3.0.0; no supported range, no old
shapes). Grants decide direct versus proposal writes; do not restore a birth
policy or `multi_writer` create flag. Hosted sharing requires relay revision 7
or later. Keep CI on an accepted People commit that implements this contract.
People makes and checks contacts. The CI recipe takes each node key and
contact file from `people contact --out FILE`, run through the People launcher
on that member's running node. Do not run a `lastdb` command to make or check
a contact.
The loopback job gates on the newest nightly LastDB release. Stable LastDB
0.23.x rejects app API 3, so that lane keeps running and does not fail
`ci-required`. Stable lane advisory until a stable LastDB with app API 3 ships; re-require it after that release.

## Local checks

This repository has no test suite. Run the non-test syntax, manifest, and versioning checks locally:

```sh
bash scripts/ci.sh
python3 -B src/org --help
```

## Venue

- GitHub is the source and review host for `EdgeVector/org`. Use `gh` for product PRs.
- The required `ci-required` job runs `scripts/ci.sh` and the standalone loopback check in `.github/workflows/ci-required.yml`. The loopback check on the newest nightly LastDB release is the gate. Stable lane advisory until a stable LastDB with app API 3 ships; re-require it after that release.
