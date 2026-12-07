# Org

Release compatibility and version sources: [VERSIONING.md](VERSIONING.md).

Org runs installed LastDB apps against organization databases configured in
[People](https://github.com/EdgeVector/people). The `org` registry package
declares `people: ^1.0.17`: People 1.0.17 or a newer stable 1.x release.
Org 1.0.4 requires a LastDB installer that supports versioned app dependencies.
That installer includes a missing People app in the install plan, keeps an
installed People version that satisfies the range, and asks before changing an
installed version to satisfy it. Older installers remain on the legacy Org
listing; they cannot install Org 1.0.4 through their signed registry list.
People 1.0.17 checks that the selected LastDB supports owner API 55, whose
grants decide writes in every shared database: `write` publishes directly,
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

## Checks

```sh
bash .lastgit/ci.sh
python3 -B src/org --help
```

Required CI runs `.lastgit/ci.sh` plus the loopback integration job in
[`.github/workflows/ci-required.yml`](.github/workflows/ci-required.yml).
The loopback job gates on the newest stable LastDB release. The newest
nightly runs the same commands as a warning that does not block.

## Links

- Repository: https://github.com/EdgeVector/org
- People: https://github.com/EdgeVector/people
- LastDB: https://lastdb.com
- Agent guide: https://lastdb.com/llms.txt
- License: [Apache-2.0](LICENSE)
