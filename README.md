# Org

**Run an installed LastDB app in a named team database saved in People.**

A [LastDB](https://lastdb.com) app. LastDB lets you build collaborative apps without running infrastructure.

[App page](https://lastdb.com/apps/org) · [All apps](https://lastdb.com/apps) · [Install LastDB](https://lastdb.com/docs/install) · [Build an app](https://lastdb.com/developer)

Release compatibility and version sources: [VERSIONING.md](VERSIONING.md).

Org runs installed LastDB apps against organization databases configured in
[People](https://github.com/EdgeVector/people).

With People, Org and Brain installed on the selected LastDB node:

```sh
people db create work --org
people db attach-app work brain
org work brain init
org work brain get project-note
```

People owns invitations, signed grants and per-app database bindings.

## Checks

```sh
bash scripts/ci.sh
python3 -B src/org --help
```

Required CI is [`.github/workflows/ci-required.yml`](.github/workflows/ci-required.yml).

## Links

- Repository: https://github.com/EdgeVector/org
- People: https://github.com/EdgeVector/people
- LastDB: https://lastdb.com
- Agent guide: https://lastdb.com/llms.txt
- License: [Apache-2.0](LICENSE)
