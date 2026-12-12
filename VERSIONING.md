# Org compatibility contract

The registry-installed Python Org launcher is a stable 1.x app. Its release follows the [common LastDB app versioning policy](https://github.com/EdgeVector/lastdb/blob/main/docs/app-versioning.md).

A `stable` registry channel is a distribution lane. It does not change the app's declared stability or compatibility promise.

## Supported public contract

- `org ORG APP ...` resolves an installed app's saved organization database binding through People's `db app-binding` command and delegates the remaining arguments to LastDB's database-bound app launcher.
- The launcher preserves command arguments, target database selection and the delegated command's exit behavior. Missing dependencies or bindings fail without selecting another database.
- People owns the durable database bindings, invitations and publisher-signed grants. Org does not introduce a separate record model or a birth policy. Compatible upgrades preserve existing bindings and access boundaries.

The supported People range is `^1.1.0`; on the app API 2 list that resolves to People 1.3.0 or later. Org 1.1 declares `"app_api_version": 2` and runs only on a LastDB node that speaks the strict API contract (API 65, app API 2, LastDB SDK 2.0.3); the node registers no app that declares another version. The launcher's commands, arguments and exit behavior are unchanged, so this is a minor release. Hosted sharing requires relay revision 7. Native installation handles missing dependencies and approval of installed dependency upgrades.

An incompatible launcher, binding or dependency-major change requires a major release. Compatible additions are minor releases; compatible fixes, documentation and release tooling are patches.

## Version sources and release evidence

`lastdb-app.json` is the registry launcher's sole release-version producer, so `app-versioning.json` declares no additional sources.

The existing required workflow checks the source and manifest, then runs the Python launcher with accepted People and stock Brain on an isolated loopback session. It exercises saved bindings, database isolation and direct member publication with the owner offline. Review those actual results before publication; the source alignment check is separate evidence.
