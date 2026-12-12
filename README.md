# Org

**Run an installed LastDB app in a named team database saved in People.**

A [LastDB](https://lastdb.com) app. LastDB lets you build collaborative apps without running infrastructure.

[App page](https://lastdb.com/apps/org) · [All apps](https://lastdb.com/apps) · [Install LastDB](https://lastdb.com/docs/install) · [Build an app](https://lastdb.com/developer)

Release compatibility and version sources: [VERSIONING.md](VERSIONING.md).

Org runs installed LastDB apps against organization databases configured in
[People](https://github.com/EdgeVector/people). The `org` registry package
declares `people: ^2.0.0`: People 2.0.0 or a newer stable 2.x release.
People 2.0 makes and checks contacts itself (`people contact`), and no part
of Org runs a LastDB contact command.
Org 2.0 declares `"app_api_version": 2` and needs a LastDB node that speaks
the strict API contract (API 65, app API 2, LastDB SDK 2.0.3). The installer
includes a missing People app in the install plan, keeps an installed People
version that satisfies the range, and asks before changing an installed
version to satisfy it. People checks that the selected LastDB speaks
exactly those versions;
its grants decide writes in every shared database: `write` publishes directly,
`submit` sends a proposal for the publisher to decide, and `read` is read only.
There is no birth policy or special database kind. Hosted sharing also needs
a relay serving revision 7 or later.

With People, Org and Brain installed on the selected LastDB node:

```sh
people db create work --org
people db attach-app work brain
org work brain init
org work brain get project-note
```

People owns invitations, signed grants and per-app database bindings. The
launcher asks the installed People app for the binding and delegates to
LastDB's database-bound app launcher. A joined writer or reader can save a
local binding after the shared database and its schemas are ready.

`lastdb app run org org work brain ...` selects the registry-installed Org
launcher explicitly.

Org's required CI exercises both apps in an isolated LastDB session with
stock Brain. It checks missing dependencies and bindings, record isolation
across databases, and direct member publication with the owner offline.
Each member's contact comes from `people contact --out FILE` on its own
running node; the owner saves it with `people person add`.

## Checks

```sh
bash scripts/ci.sh
python3 -B src/org --help
```

Required CI runs `scripts/ci.sh` plus the loopback integration job in
[`.github/workflows/ci-required.yml`](.github/workflows/ci-required.yml).
The loopback job gates on the newest nightly LastDB release. Stable LastDB
0.23.x rejects app API 2. Stable lane advisory until a stable LastDB with app API 2 ships; re-require it after that release.

## Links

- Repository: https://github.com/EdgeVector/org
- People: https://github.com/EdgeVector/people
- LastDB: https://lastdb.com
- Agent guide: https://lastdb.com/llms.txt
- License: [Apache-2.0](LICENSE)

## Contributing

Open issues and pull requests in this repository. LastDB's
[contributing guide](https://github.com/EdgeVector/lastdb/blob/main/CONTRIBUTING.md)
and [code of conduct](https://github.com/EdgeVector/lastdb/blob/main/CODE_OF_CONDUCT.md)
apply here too. Ask questions in
[LastDB Discussions](https://github.com/EdgeVector/lastdb/discussions).
